const menuButton = document.querySelector('.menu-toggle');
const nav = document.querySelector('#primary-nav');
function closeMenu() { nav.classList.remove('open'); menuButton.setAttribute('aria-expanded', 'false'); menuButton.setAttribute('aria-label', 'Open navigation'); }
menuButton?.addEventListener('click', () => {
  const open = !nav.classList.contains('open');
  nav.classList.toggle('open', open);
  menuButton.setAttribute('aria-expanded', String(open));
  menuButton.setAttribute('aria-label', open ? 'Close navigation' : 'Open navigation');
});
document.addEventListener('keydown', event => { if (event.key === 'Escape' && nav?.classList.contains('open')) { closeMenu(); menuButton.focus(); } });
document.addEventListener('click', event => { if (nav?.classList.contains('open') && !event.target.closest('.site-header')) closeMenu(); });
const config = window.INGENRX_CONFIG || {};
if (config.bookingUrl && /^https:\/\//.test(config.bookingUrl)) {
  document.querySelectorAll('a').forEach(link => {
    if (link.textContent.trim() === 'Book a discovery call') {
      link.href = config.bookingUrl;
      link.hidden = false;
    }
  });
}
const form = document.querySelector('#contact-form');
if (form) {
  let draft = '';
  if (config.contactEmail) {
    document.querySelector('#form-note').textContent = 'This opens your email app with your inquiry ready to send.';
    document.querySelector('#submit-inquiry').textContent = 'Prepare email';
  }
  form.addEventListener('submit', event => {
    event.preventDefault();
    if (!form.reportValidity()) return;
    const fields = new FormData(form);
    draft = `INGENrx discovery inquiry\n\nName: ${fields.get('name')}\nWork email: ${fields.get('email')}\nOrganization: ${fields.get('organization')}\n\nWhat I would like help with:\n${fields.get('message')}`;
    document.querySelector('#inquiry-preview').textContent = draft;
    document.querySelector('#form-result').hidden = false;
    if (config.contactEmail) {
      document.querySelector('#result-note').textContent = 'Your draft is ready in your email app. Send it there to complete your inquiry, or save a copy below.';
      window.location.href = `mailto:${encodeURIComponent(config.contactEmail)}?subject=${encodeURIComponent('Discovery call inquiry — ' + fields.get('organization'))}&body=${encodeURIComponent(draft)}`;
    }
    document.querySelector('#form-result').scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  });
  document.querySelector('#download-inquiry').addEventListener('click', () => {
    const url = URL.createObjectURL(new Blob([draft], { type: 'text/plain;charset=utf-8' }));
    const link = document.createElement('a'); link.href = url; link.download = 'INGENrx-inquiry.txt'; link.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  });
  document.querySelector('#copy-inquiry').addEventListener('click', async event => {
    try { await navigator.clipboard.writeText(draft); event.target.textContent = 'Copied'; }
    catch { event.target.textContent = 'Select and copy the text above'; }
  });
}
