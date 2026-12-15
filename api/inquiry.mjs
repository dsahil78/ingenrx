const recipient = 'sahild@ingenrx.com';
const fieldLimits = { name: 120, email: 254, organization: 160, message: 4000 };
const emailPattern = /^[^\s@<>]+@[^\s@<>]+\.[^\s@<>]+$/;
const submissionPattern = /^[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}$/i;
const maxPayloadBytes = 24576;

function response(status, message, headers = {}) {
  return Response.json({ message }, { status, headers: { 'Cache-Control': 'no-store', ...headers } });
}

export default {
  async fetch(request) {
    if (request.method === 'GET') {
      return Response.json({ available: Boolean(process.env.RESEND_API_KEY) }, {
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
    if (payload.website) return response(200, 'Thanks. Your inquiry has been sent.');

    const fields = {};
    for (const [name, limit] of Object.entries(fieldLimits)) {
      const value = typeof payload[name] === 'string' ? payload[name].trim() : '';
      if (!value || value.length > limit) return response(400, 'Please check all fields and try again.');
      fields[name] = value;
    }
    if (!emailPattern.test(fields.email) || !submissionPattern.test(payload.submissionId)) {
      return response(400, 'Please enter a valid email address and try again.');
    }

    const apiKey = process.env.RESEND_API_KEY;
    const from = process.env.INQUIRY_FROM_EMAIL || 'INGENrx Website <inquiries@ingenrx.com>';
    if (!apiKey) return response(503, 'Online submission is temporarily unavailable. Please email us directly.');

    try {
      const delivery = await fetch('https://api.resend.com/emails', {
        method: 'POST',
        headers: {
          Authorization: `Bearer ${apiKey}`,
          'Content-Type': 'application/json',
          'Idempotency-Key': `website-inquiry/${payload.submissionId}`,
        },
        body: JSON.stringify({
          from,
          to: [recipient],
          reply_to: fields.email,
          subject: 'New inquiry from the INGENrx website',
          text: `Name: ${fields.name}\nEmail: ${fields.email}\nOrganization: ${fields.organization}\n\n${fields.message}`,
        }),
        signal: AbortSignal.timeout(8000),
      });
      if (delivery.ok) return response(200, 'Thanks. Your inquiry has been sent.');
      console.error('Inquiry email was not accepted by the provider.', delivery.status);
    } catch {
      console.error('Inquiry email provider could not be reached.');
    }

    return response(502, 'We couldn’t send your inquiry. Please try again or email us directly.');
  },
};
