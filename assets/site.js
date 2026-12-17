const privacyBanner = document.querySelector('.privacy-banner');
if (privacyBanner) {
  const preferenceKey = 'ingenrx-privacy-preferences-v3';
  const legacyKey = 'ingenrx-analytics-consent-v2';
  const preferencesButton = document.querySelector('.privacy-preferences');
  const quickChoices = privacyBanner.querySelector('#privacy-quick-choices');
  const configuration = privacyBanner.querySelector('#privacy-configuration');
  const configureButton = privacyBanner.querySelector('#privacy-configure');
  const analyticsCheckbox = privacyBanner.querySelector('#privacy-analytics');
  const journeysCheckbox = privacyBanner.querySelector('#privacy-journeys');
  let preference = null;
  let analyticsStarted = false;
  let openedFromFooter = false;
  let storageUnavailable = false;

  function storedPreference() {
    if (storageUnavailable) return preference;
    try {
      const saved = JSON.parse(localStorage.getItem(preferenceKey));
      return saved && typeof saved.analytics === 'boolean' && typeof saved.journeys === 'boolean' ? saved : null;
    }
    catch { return null; }
  }

  function storePreference(next) {
    preference = next;
    try {
      localStorage.setItem(preferenceKey, JSON.stringify(next));
      localStorage.removeItem(legacyKey);
    } catch { storageUnavailable = true; }
  }

  // Preserve choices made under the previous banner, which described both analytics purposes.
  try {
    if (!storedPreference()) {
      const legacy = localStorage.getItem(legacyKey);
      if (legacy === 'accepted' || legacy === 'declined') {
        storePreference({ analytics: legacy === 'accepted', journeys: legacy === 'accepted' });
      }
    }
  } catch { storageUnavailable = true; }

  const sessionKey = 'ingenrx-website-session-v1';
  const sessionIdleMs = 30 * 60 * 1000;
  const canonical = document.querySelector('link[rel="canonical"]');
  const pagePath = canonical ? new URL(canonical.href).pathname : '';
  let visit = null;
  let trackingPage = false;
  let visibleSince = null;
  let heartbeat;

  function readVisit() {
    try {
      const saved = JSON.parse(sessionStorage.getItem(sessionKey));
      return saved && Array.isArray(saved.pages) && typeof saved.sessionId === 'string'
        && Number.isFinite(saved.updatedAt) && Number.isFinite(saved.visibleMs) && Number.isInteger(saved.version)
        ? saved : null;
    }
    catch { return null; }
  }

  function newVisit() {
    const params = new URLSearchParams(location.search);
    const previous = document.referrer ? new URL(document.referrer) : null;
    const campaign = key => {
      const value = params.get(key);
      return value && /^[a-z0-9 ._-]{1,80}$/i.test(value) ? value : '';
    };
    return {
      sessionId: crypto.randomUUID(), version: 0, pages: [], visibleMs: 0, updatedAt: Date.now(),
      context: {
        referrer: previous ? (previous.origin === location.origin ? previous.origin + previous.pathname : previous.origin).slice(0, 500) : '',
        utmSource: campaign('utm_source'), utmMedium: campaign('utm_medium'), utmCampaign: campaign('utm_campaign'),
      },
    };
  }

  function expiredVisit() {
    return !visit || Date.now() - visit.updatedAt >= sessionIdleMs || visit.visibleMs >= 8 * 60 * 60 * 1000;
  }

  function sendVisit() {
    if (!visit || !storedPreference()?.journeys) return;
    visit.version += 1;
    visit.updatedAt = Date.now();
    try { sessionStorage.setItem(sessionKey, JSON.stringify(visit)); } catch { /* Page-local tracking remains available. */ }
    fetch('/api/session/', {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, keepalive: true,
      body: JSON.stringify({
        sessionId: visit.sessionId, version: visit.version, pages: visit.pages,
        visibleSeconds: Math.floor(visit.visibleMs / 1000), context: visit.context,
      }),
    }).catch(() => { /* A later snapshot can recover the session. */ });
  }

  function recordVisibleTime() {
    if (visibleSince === null || !visit || !storedPreference()?.journeys) return;
    const now = performance.now();
    visit.visibleMs = Math.min(8 * 60 * 60 * 1000, visit.visibleMs + Math.max(0, now - visibleSince));
    visibleSince = now;
    sendVisit();
  }

  function stopVisitTimer() {
    clearInterval(heartbeat);
    visibleSince = null;
  }

  function syncVisit() {
    if (!storedPreference()?.journeys) {
      stopVisitTimer();
      trackingPage = false;
      visit = null;
      try { sessionStorage.removeItem(sessionKey); } catch { /* Storage may be unavailable. */ }
      return;
    }
    if (!privacyBanner.dataset.analyticsSrc || !pagePath || document.visibilityState !== 'visible' || visibleSince !== null) return;
    if (!trackingPage) visit = readVisit();
    if (expiredVisit() || (!trackingPage && visit.pages.length >= 50)) {
      visit = newVisit();
      trackingPage = false;
    }
    if (!trackingPage) {
      visit.pages.push(pagePath);
      trackingPage = true;
      sendVisit();
    }
    visibleSince = performance.now();
    heartbeat = setInterval(recordVisibleTime, 60000);
  }

  document.addEventListener('visibilitychange', () => {
    if (document.visibilityState === 'hidden') {
      recordVisibleTime();
      stopVisitTimer();
    } else syncVisit();
  });
  window.addEventListener('pagehide', () => {
    recordVisibleTime();
    stopVisitTimer();
    trackingPage = false;
  });

  function startAnalytics() {
    const path = privacyBanner.dataset.analyticsSrc;
    if (!path || analyticsStarted || !storedPreference()?.analytics) return;
    analyticsStarted = true;
    window.va = window.va || function () { (window.vaq = window.vaq || []).push(arguments); };
    window.va('beforeSend', event => storedPreference()?.analytics ? event : null);
    const script = document.createElement('script');
    script.src = path;
    script.async = true;
    document.head.append(script);
  }

  function syncPreference() {
    preference = storedPreference();
    privacyBanner.hidden = preference !== null;
    configuration.hidden = true;
    quickChoices.hidden = false;
    configureButton.setAttribute('aria-expanded', 'false');
    startAnalytics();
    syncVisit();
  }

  function configurePreferences() {
    const saved = storedPreference();
    analyticsCheckbox.checked = saved?.analytics === true;
    journeysCheckbox.checked = saved?.journeys === true;
    privacyBanner.hidden = false;
    quickChoices.hidden = true;
    configuration.hidden = false;
    configureButton.setAttribute('aria-expanded', 'true');
    analyticsCheckbox.focus();
  }

  function savePreferences(next) {
    storePreference(next);
    syncPreference();
    if (openedFromFooter) preferencesButton.focus();
    openedFromFooter = false;
  }

  privacyBanner.querySelectorAll('[data-consent]').forEach(button => {
    button.addEventListener('click', () => {
      const accepted = button.dataset.consent === 'accepted';
      savePreferences({ analytics: accepted, journeys: accepted });
    });
  });
  configureButton.addEventListener('click', configurePreferences);
  privacyBanner.querySelector('#privacy-save').addEventListener('click', () => {
    savePreferences({ analytics: analyticsCheckbox.checked, journeys: journeysCheckbox.checked });
  });
  privacyBanner.querySelector('#privacy-back').addEventListener('click', () => {
    configuration.hidden = true;
    quickChoices.hidden = false;
    configureButton.setAttribute('aria-expanded', 'false');
    configureButton.focus();
  });
  preferencesButton.hidden = false;
  preferencesButton.addEventListener('click', () => {
    openedFromFooter = true;
    configurePreferences();
  });
  window.addEventListener('storage', event => {
    if (event.key === preferenceKey || event.key === null) syncPreference();
  });
  window.addEventListener('pageshow', event => { if (event.persisted) syncPreference(); });
  syncPreference();
}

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
    description: 'We help teams redesign workflows, launch digital products, and test AI in everyday operations.',
    link: '/services/', label: 'Explore our services'
  },
  digital: {
    title: 'Build digital<br>experiences<br><em>that work.</em>',
    description: 'Design and launch websites, mobile apps, and storefronts around the tasks your customers need to complete.',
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
    if (['Request a discovery call', 'Book a discovery call'].includes(link.textContent.trim())) {
      link.href = config.bookingUrl;
      link.textContent = 'Book a discovery call';
      link.hidden = false;
    }
  });
}
const form = document.querySelector('#contact-form');
if (form) {
  const fields = form.querySelector('fieldset');
  const button = form.querySelector('button[type="submit"]');
  const inputs = document.querySelector('#inquiry-inputs');
  const confirmation = document.querySelector('#inquiry-confirmation');
  const status = document.querySelector('#inquiry-status');
  const emailFallback = document.querySelector('#inquiry-email-fallback');
  const fallback = 'We couldn’t send your inquiry. Please try again or email us directly.';
  let submissionId;

  form.addEventListener('input', () => {
    submissionId = undefined;
    status.textContent = '';
    status.classList.remove('is-error');
    emailFallback.hidden = true;
  });
  form.addEventListener('focusin', () => {
    fetch(form.action, { signal: AbortSignal.timeout(3500), cache: 'no-store' })
      .catch(() => { /* Submission will still make its own request. */ });
  }, { once: true });
  document.querySelector('#inquiry-again').addEventListener('click', () => {
    confirmation.hidden = true;
    inputs.hidden = false;
    form.elements.namedItem('name').focus();
  });
  form.addEventListener('submit', async event => {
    event.preventDefault();
    if (fields.disabled || inputs.hidden || !form.reportValidity()) return;

    submissionId ??= crypto.randomUUID();
    const data = Object.fromEntries(new FormData(form));
    const params = new URLSearchParams(location.search);
    const previousPage = document.referrer ? new URL(document.referrer) : null;
    const campaign = name => {
      const value = params.get(name);
      return value && /^[a-z0-9 ._-]{1,80}$/i.test(value) ? value : '';
    };
    const context = {
      referrer: previousPage ? (previousPage.origin === location.origin ? previousPage.origin + previousPage.pathname : previousPage.origin).slice(0, 500) : '',
      utmSource: campaign('utm_source'),
      utmMedium: campaign('utm_medium'),
      utmCampaign: campaign('utm_campaign'),
    };
    const subject = encodeURIComponent('Discovery inquiry from ' + data.organization);
    const body = encodeURIComponent(`Name: ${data.name}\nEmail: ${data.email}\nOrganization: ${data.organization}\n\n${data.message}`);
    emailFallback.href = `${document.querySelector('#contact-email').getAttribute('href')}?subject=${subject}&body=${body}`;
    emailFallback.hidden = true;
    fields.disabled = true;
    button.textContent = 'Sending…';
    status.textContent = '';
    status.classList.remove('is-error');

    try {
      const result = await fetch(form.action, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ ...data, submissionId, context }),
        signal: AbortSignal.timeout(16000),
        keepalive: true,
      });
      const payload = await result.json();
      if (!result.ok) {
        status.textContent = payload.message || fallback;
        status.classList.add('is-error');
        emailFallback.hidden = result.status < 500 && result.status !== 429;
        return;
      }
      form.reset();
      submissionId = undefined;
      inputs.hidden = true;
      confirmation.hidden = false;
      document.querySelector('#inquiry-thanks').focus({ preventScroll: true });
      confirmation.scrollIntoView({ block: 'center', behavior: 'instant' });
    } catch {
      status.textContent = fallback;
      status.classList.add('is-error');
      emailFallback.hidden = false;
    } finally {
      fields.disabled = false;
      button.textContent = 'Send inquiry';
    }
  });
  form.hidden = false;
}
