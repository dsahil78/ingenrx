export function visitorContext(request, context) {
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
