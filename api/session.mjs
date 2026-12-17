import { visitorContext } from '../lib/visitor-context.mjs';

const sessionIdPattern = /^[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}$/i;
const pathPattern = /^\/(?:[a-z0-9-]+\/)*$/;
const maxBytes = 16384;

export default {
  async fetch(request) {
    const result = (status) => new Response(null, { status, headers: { 'Cache-Control': 'no-store' } });
    if (request.method !== 'POST') return result(405);
    if (request.headers.get('Origin') !== new URL(request.url).origin) return result(403);
    if (request.headers.get('Content-Type')?.split(';')[0].trim() !== 'application/json') return result(415);
    if (Number(request.headers.get('Content-Length')) > maxBytes) return result(413);

    let payload;
    try {
      const body = await request.text();
      if (Buffer.byteLength(body) > maxBytes) return result(413);
      payload = JSON.parse(body);
    } catch {
      return result(400);
    }
    if (!payload || typeof payload !== 'object'
        || typeof payload.sessionId !== 'string' || !sessionIdPattern.test(payload.sessionId)
        || !Number.isSafeInteger(payload.version) || payload.version < 1 || payload.version > 10000
        || !Number.isInteger(payload.visibleSeconds) || payload.visibleSeconds < 0 || payload.visibleSeconds > 28800
        || !Array.isArray(payload.pages) || payload.pages.length < 1 || payload.pages.length > 50
        || !payload.pages.every(page => typeof page === 'string' && page.length <= 160 && pathPattern.test(page))) {
      return result(400);
    }

    const sheetUrl = process.env.INQUIRY_SHEET_URL;
    const secret = process.env.INQUIRY_SHARED_SECRET;
    if (!sheetUrl || !secret) return result(503);
    try {
      const delivery = await fetch(sheetUrl, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          operation: 'session',
          secret,
          sessionId: payload.sessionId,
          version: payload.version,
          pages: payload.pages,
          visibleSeconds: payload.visibleSeconds,
          context: visitorContext(request, payload.context),
        }),
        signal: AbortSignal.timeout(12000),
      });
      if (delivery.ok && (await delivery.json()).saved === true) return result(204);
    } catch {
      // Analytics failures must never interrupt browsing or inquiry submissions.
    }
    return result(502);
  },
};
