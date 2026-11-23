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
const heroTabs = [...document.querySelectorAll('.hero-tab')];
const heroSlides = {
  business: {
    kicker: 'DIGITAL & PROCESS TRANSFORMATION',
    title: 'Improve how<br>your business<br><em>works.</em>',
    description: 'Simplify processes. Build digital products. Put AI to work.<br> We turn your next challenge into a practical way forward.',
    link: '/services/', label: 'Explore our services'
  },
  digital: {
    kicker: 'DIGITAL PRODUCTS & EXPERIENCES',
    title: 'Build digital<br>experiences<br><em>that work.</em>',
    description: 'Build a new digital product or improve one people already use. From the first idea to a release that makes a difference.',
    link: '/services/digital-transformation/', label: 'Explore digital transformation'
  },
  ai: {
    kicker: 'AI ENABLEMENT & ADOPTION',
    title: 'Practical AI.<br>Real-world<br><em>progress.</em>',
    description: 'Start with a task your team repeats. Test where AI can help, keep people involved, and measure what changes.',
    link: '/services/ai-enablement-adoption/', label: 'Explore AI enablement'
  }
};
function selectHeroTab(tab) {
  const slide = heroSlides[tab.dataset.slide];
  heroTabs.forEach(item => {
    item.setAttribute('aria-selected', String(item === tab));
    item.tabIndex = item === tab ? 0 : -1;
  });
  document.querySelector('#hero-panel').setAttribute('aria-labelledby', tab.id);
  document.querySelector('#hero-kicker').textContent = slide.kicker;
  document.querySelector('#hero-title').innerHTML = slide.title;
  document.querySelector('#hero-description').innerHTML = slide.description;
  const link = document.querySelector('#hero-service-link');
  link.href = slide.link; link.textContent = slide.label;
}
heroTabs.forEach((tab, index) => {
  tab.addEventListener('click', () => selectHeroTab(tab));
  tab.addEventListener('keydown', event => {
    let next;
    if (event.key === 'ArrowRight') next = (index + 1) % heroTabs.length;
    if (event.key === 'ArrowLeft') next = (index - 1 + heroTabs.length) % heroTabs.length;
    if (event.key === 'Home') next = 0;
    if (event.key === 'End') next = heroTabs.length - 1;
    if (next !== undefined) { event.preventDefault(); heroTabs[next].focus(); selectHeroTab(heroTabs[next]); }
  });
});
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
