import { waitUntil } from '@vercel/functions';

const fieldLimits = { name: 120, email: 254, organization: 160, message: 4000 };
const emailPattern = /^[^\s@<>]+@[^\s@<>]+\.[^\s@<>]+$/;
const submissionPattern = /^[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}$/i;
const maxPayloadBytes = 24576;

function leadContext(request, context) {
  const agent = request.headers.get('User-Agent') || '';
  const device = /iPad|Tablet|Android(?!.*Mobile)/i.test(agent) ? 'Tablet'
    : /Mobile|iPhone|iPod|Android/i.test(agent) ? 'Mobile'
    : agent ? 'Desktop' : '';
  const browser = /Edg(?:A|iOS)?\//i.test(agent) ? 'Edge'
    : /OPR\//i.test(agent) ? 'Opera'
    : /Firefox|FxiOS/i.test(agent) ? 'Firefox'
    : /Chrome|CriOS/i.test(agent) ? 'Chrome'
    : /Safari/i.test(agent) ? 'Safari' : 'Other';
  const operatingSystem = /iPhone|iPad|iPod/i.test(agent) ? 'iOS'
    : /Android/i.test(agent) ? 'Android'
    : /Windows/i.test(agent) ? 'Windows'
    : /CrOS/i.test(agent) ? 'ChromeOS'
    : /Macintosh|Mac OS/i.test(agent) ? 'macOS'
    : /Linux/i.test(agent) ? 'Linux' : 'Other';

  let referrer = '';
  try {
    const url = new URL(context?.referrer);
    if (['http:', 'https:'].includes(url.protocol)) {
      referrer = url.origin === new URL(request.url).origin ? url.pathname : url.origin;
    }
  } catch {
    // Direct visits may have no referrer.
  }
  const campaign = name => {
    const value = context?.[name];
    return typeof value === 'string' && /^[a-z0-9 ._-]{1,80}$/i.test(value) ? value : '';
  };
  const header = (name, pattern) => {
    const value = request.headers.get(name) || '';
    return pattern.test(value) ? value : '';
  };

  return {
    country: header('x-vercel-ip-country', /^[A-Z]{2}$/),
    region: header('x-vercel-ip-country-region', /^[A-Z0-9]{1,3}$/i),
    device,
    browser: agent ? browser : '',
    operatingSystem: agent ? operatingSystem : '',
    referrer: referrer.slice(0, 250),
    utmSource: campaign('utmSource'),
    utmMedium: campaign('utmMedium'),
    utmCampaign: campaign('utmCampaign'),
  };
}

function response(status, message, headers = {}) {
  return Response.json({ message }, { status, headers: { 'Cache-Control': 'no-store', ...headers } });
}

async function sendNotification(sheetUrl, secret, submissionId) {
  try {
    const result = await fetch(sheetUrl, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ operation: 'notify', secret, submissionId }),
      signal: AbortSignal.timeout(12000),
    });
    if (!result.ok || (await result.json()).notified !== true) {
      console.error('Inquiry notification pending or failed.');
    }
  } catch {
    console.error('Inquiry notification could not be requested.');
  }
}

export default {
  async fetch(request) {
    const sheetUrl = process.env.INQUIRY_SHEET_URL;
    const secret = process.env.INQUIRY_SHARED_SECRET;
    const configured = Boolean(sheetUrl && secret);
    if (request.method === 'GET') {
      return Response.json({ available: configured }, {
        headers: { 'Cache-Control': 'no-store' },
      });
    }
    if (request.method !== 'POST') {
      return response(405, 'Use POST to submit an inquiry.', { Allow: 'GET, POST' });
    }

    const origin = request.headers.get('Origin');
    if (origin && origin !== new URL(request.url).origin) {
      return response(403, 'Submit your inquiry from the INGENrx contact page.');
    }
    if (request.headers.get('Content-Type')?.split(';')[0].trim() !== 'application/json') {
      return response(415, 'Submit your inquiry as JSON.');
    }
    if (Number(request.headers.get('Content-Length')) > maxPayloadBytes) {
      return response(413, 'Your inquiry is too long.');
    }

    let payload;
    try {
      const body = await request.text();
      if (Buffer.byteLength(body) > maxPayloadBytes) return response(413, 'Your inquiry is too long.');
      payload = JSON.parse(body);
    } catch {
      return response(400, 'Please check your inquiry and try again.');
    }
    if (!payload || typeof payload !== 'object' || Array.isArray(payload)) {
      return response(400, 'Please check your inquiry and try again.');
    }
    if (payload.website) return response(200, 'Thanks. We’ve received your inquiry.');

    const fields = {};
    for (const [name, limit] of Object.entries(fieldLimits)) {
      const value = typeof payload[name] === 'string' ? payload[name].trim() : '';
      if (!value || value.length > limit) return response(400, 'Please check all fields and try again.');
      fields[name] = value;
    }
    if (!emailPattern.test(fields.email) || typeof payload.submissionId !== 'string' || !submissionPattern.test(payload.submissionId)) {
      return response(400, 'Please enter a valid email address and try again.');
    }

    if (!configured) return response(503, 'Online submission is temporarily unavailable. Please email us directly.');

    try {
      const delivery = await fetch(sheetUrl, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          ...fields,
          context: leadContext(request, payload.context),
          operation: 'save',
          submissionId: payload.submissionId,
          secret,
        }),
        signal: AbortSignal.timeout(12000),
      });
      if (delivery.ok) {
        const saved = await delivery.json();
        if (saved.saved === true) {
          if (saved.notificationPending === true) {
            try {
              waitUntil(sendNotification(sheetUrl, secret, payload.submissionId));
            } catch {
              console.error('Inquiry notification will be handled by the scheduled Google task.');
            }
          }
          return response(200, 'Thanks. We’ve received your inquiry.');
        }
      }
      console.error('Inquiry could not be saved.', delivery.status);
    } catch {
      console.error('Inquiry storage could not be reached.');
    }

    return response(502, 'We couldn’t send your inquiry. Please try again or email us directly.');
  },
};
