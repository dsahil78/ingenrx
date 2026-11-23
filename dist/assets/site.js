const menuButton = document.querySelector('.menu-toggle');
const nav = document.querySelector('#primary-nav');
const header = document.querySelector('.site-header');
const pageHero = document.querySelector('.immersive-hero, .page-intro');
if (header) {
  let heroBottom = 0;
  let headerBottom = 0;
  let solid = header.classList.contains('is-scrolled');
  let restoreTransition;
  let transitionEndsAt = 0;
  const updateHeader = (immediate = false) => {
    const remaining = heroBottom - window.scrollY;
    // Finish the change while the whole header is still above the dark hero.
    // Separate enter/exit boundaries prevent flicker during small scroll reversals.
    const next = !pageHero || remaining <= headerBottom + (solid ? 120 : 80);
    const crossedContent = next && remaining <= headerBottom;
    const instant = immediate || (crossedContent && (next !== solid || performance.now() < transitionEndsAt));
    if (next === solid && !instant) return;
    if (instant) {
      header.classList.add('header-instant');
      cancelAnimationFrame(restoreTransition);
    }
    solid = next;
    transitionEndsAt = instant ? 0 : performance.now() + 160;
    header.classList.toggle('is-scrolled', solid);
    if (instant) {
      restoreTransition = requestAnimationFrame(() => {
        restoreTransition = requestAnimationFrame(() => header.classList.remove('header-instant'));
      });
    }
  };
  const measureHeader = () => {
    headerBottom = header.getBoundingClientRect().bottom;
    heroBottom = pageHero ? pageHero.getBoundingClientRect().bottom + window.scrollY : 0;
    updateHeader(true);
  };
  // Cached geometry keeps scroll handling free of repeated layout measurements.
  window.addEventListener('scroll', () => updateHeader(), { passive: true });
  window.addEventListener('resize', measureHeader);
  window.addEventListener('pageshow', measureHeader);
  window.addEventListener('load', measureHeader);
  const headerResize = new ResizeObserver(measureHeader);
  headerResize.observe(header);
  if (pageHero) headerResize.observe(pageHero);
  measureHeader();
}
const dropdowns = [...document.querySelectorAll('.nav-dropdown')];
const desktopHover = window.matchMedia('(min-width: 901px) and (hover: hover) and (pointer: fine)');
const dropdownTimers = new Map();
function cancelDropdownTimer(dropdown) {
  clearTimeout(dropdownTimers.get(dropdown));
  dropdownTimers.delete(dropdown);
}
function positionDropdown(dropdown) {
  const panel = dropdown.querySelector('.nav-panel');
  panel.style.removeProperty('left');
  if (window.innerWidth <= 900 || !dropdown.open) return;
  const trigger = dropdown.getBoundingClientRect();
  const width = panel.getBoundingClientRect().width;
  const left = Math.max(16, Math.min(trigger.left - 16, window.innerWidth - width - 16));
  panel.style.left = `${left - trigger.left}px`;
}
function closeDropdowns() { dropdowns.forEach(dropdown => { cancelDropdownTimer(dropdown); dropdown.open = false; }); }
dropdowns.forEach(dropdown => {
  dropdown.addEventListener('pointerenter', () => {
    if (!desktopHover.matches) return;
    cancelDropdownTimer(dropdown);
    dropdownTimers.set(dropdown, setTimeout(() => {
      closeDropdowns(); dropdown.open = true; positionDropdown(dropdown);
    }, 70));
  });
  dropdown.addEventListener('pointerleave', () => {
    if (!desktopHover.matches) return;
    cancelDropdownTimer(dropdown);
    dropdownTimers.set(dropdown, setTimeout(() => { dropdown.open = false; }, 200));
  });
  dropdown.querySelector('summary').addEventListener('click', event => {
    // Keep an already-hovered menu open on mouse click; keyboard and touch toggle normally.
    if (desktopHover.matches && event.detail > 0 && dropdown.open) event.preventDefault();
  });
  dropdown.addEventListener('toggle', () => { if (dropdown.open) positionDropdown(dropdown); });
});
window.addEventListener('resize', () => dropdowns.forEach(positionDropdown));
desktopHover.addEventListener('change', closeDropdowns);
function closeMenu() { nav.classList.remove('open'); menuButton.setAttribute('aria-expanded', 'false'); menuButton.setAttribute('aria-label', 'Open navigation'); closeDropdowns(); }
menuButton?.addEventListener('click', () => {
  const open = !nav.classList.contains('open');
  nav.classList.toggle('open', open);
  menuButton.setAttribute('aria-expanded', String(open));
  menuButton.setAttribute('aria-label', open ? 'Close navigation' : 'Open navigation');
});
document.addEventListener('keydown', event => {
  if (event.key !== 'Escape') return;
  const expanded = dropdowns.find(dropdown => dropdown.open);
  if (expanded) { cancelDropdownTimer(expanded); expanded.open = false; expanded.querySelector('summary').focus(); }
  else if (nav?.classList.contains('open')) { closeMenu(); menuButton.focus(); }
});
document.addEventListener('click', event => {
  if (!event.target.closest('.site-header')) { closeDropdowns(); if (nav?.classList.contains('open')) closeMenu(); }
});
nav?.addEventListener('click', event => { if (event.target.closest('a')) closeMenu(); });
nav?.addEventListener('focusout', () => {
  requestAnimationFrame(() => { if (!nav.contains(document.activeElement)) closeDropdowns(); });
});
const config = window.INGENRX_CONFIG || {};
const heroTabs = [...document.querySelectorAll('.hero-tab')];
const heroPhotos = [...document.querySelectorAll('.hero-photograph')];
const heroSlides = {
  business: {
    title: 'Improve how<br>your business<br><em>works.</em>',
    description: 'Simplify processes. Build digital products. Put AI to work.<br> We turn your next challenge into a practical way forward.',
    link: '/services/', label: 'Explore our services'
  },
  digital: {
    title: 'Build digital<br>experiences<br><em>that work.</em>',
    description: 'Build a new digital product or improve one people already use. From the first idea to a release that makes a difference.',
    link: '/services/digital-transformation/', label: 'Explore digital transformation'
  },
  ai: {
    title: 'Practical AI.<br>Real-world<br><em>progress.</em>',
    description: 'Start with a task your team repeats. Test where AI can help, keep people involved, and measure what changes.',
    link: '/services/ai-enablement-adoption/', label: 'Explore AI enablement'
  }
};
let restartHeroRotation = () => {};
function showHeroPhoto(photo) {
  if (!photo?.complete || !photo.naturalWidth) return;
  heroPhotos.forEach(item => item.classList.toggle('is-current', item === photo));
}

heroPhotos.forEach(photo => {
  photo.addEventListener('load', () => {
    const activeTab = heroTabs.find(tab => tab.getAttribute('aria-selected') === 'true');
    if (photo.dataset.heroPhoto === activeTab?.dataset.slide) showHeroPhoto(photo);
  });
});

function selectHeroTab(tab, manual = true) {
  const slide = heroSlides[tab.dataset.slide];
  heroTabs.forEach(item => {
    item.setAttribute('aria-selected', String(item === tab));
    item.tabIndex = item === tab ? 0 : -1;
  });
  document.querySelector('#hero-panel').setAttribute('aria-labelledby', tab.id);
  document.querySelector('#hero-title').innerHTML = slide.title;
  document.querySelector('#hero-description').innerHTML = slide.description;
  const link = document.querySelector('#hero-service-link');
  link.href = slide.link; link.textContent = slide.label;
  showHeroPhoto(heroPhotos.find(photo => photo.dataset.heroPhoto === tab.dataset.slide));
  if (manual) restartHeroRotation();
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
if (heroTabs.length) {
  const hero = document.querySelector('.immersive-hero');
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
  const hoveredControls = new Set();
  const visibleThreshold = 0.3;
  let visible = false;
  let rotationTimer;
  restartHeroRotation = () => {
    clearTimeout(rotationTimer);
    const focusInContent = hero.contains(document.activeElement);
    if (reducedMotion.matches || !visible || document.hidden || focusInContent || hoveredControls.size) return;
    rotationTimer = setTimeout(() => {
      // Scrolling can move the hero before the observer delivers its next update.
      const bounds = hero.getBoundingClientRect();
      const visibleHeight = Math.min(bounds.bottom, window.innerHeight) - Math.max(bounds.top, 0);
      if (visibleHeight < bounds.height * visibleThreshold) return;
      const current = heroTabs.findIndex(tab => tab.getAttribute('aria-selected') === 'true');
      selectHeroTab(heroTabs[(current + 1) % heroTabs.length], false);
      restartHeroRotation();
    }, 6000);
  };
  hero.addEventListener('focusin', restartHeroRotation);
  hero.addEventListener('focusout', () => requestAnimationFrame(restartHeroRotation));
  hero.querySelectorAll('.hero-tabs, .hero-message .actions').forEach(controls => {
    controls.addEventListener('pointerenter', event => {
      if (event.pointerType !== 'mouse') return;
      hoveredControls.add(controls); restartHeroRotation();
    });
    controls.addEventListener('pointerleave', () => { hoveredControls.delete(controls); restartHeroRotation(); });
  });
  new IntersectionObserver(([entry]) => {
    visible = entry.isIntersecting && entry.intersectionRatio >= visibleThreshold;
    restartHeroRotation();
  }, { threshold: [0, visibleThreshold] }).observe(hero);
  document.addEventListener('visibilitychange', restartHeroRotation);
  window.addEventListener('pagehide', () => clearTimeout(rotationTimer));
  window.addEventListener('pageshow', restartHeroRotation);
  reducedMotion.addEventListener('change', restartHeroRotation);
}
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
