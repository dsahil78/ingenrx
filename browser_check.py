from playwright.sync_api import sync_playwright
from pathlib import Path

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={'width':1440,'height':1000}, device_scale_factor=1)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    for width in (390, 1440):
        page.set_viewport_size({'width':width, 'height':900})
        for route in ('/', '/services/digital-transformation/'):
            page.goto('http://localhost:4173'+route, wait_until='networkidle')
            hero_bottom = page.locator('.immersive-hero, .page-intro').bounding_box()['height']
            header_bottom = page.locator('.site-header').evaluate('el => el.getBoundingClientRect().bottom')
            # The header must change before white content reaches any part of it.
            page.evaluate('(y) => window.scrollTo({top:y,behavior:"instant"})', hero_bottom-header_bottom-60)
            page.wait_for_function("document.querySelector('.site-header').classList.contains('is-scrolled')")
            # Reproduce the user's screenshot: a small remnant of hero at the top.
            page.evaluate('(y) => window.scrollTo({top:y,behavior:"instant"})', hero_bottom-15)
            page.wait_for_function("getComputedStyle(document.querySelector('.nav-wrap'), '::before').opacity === '1'", timeout=500)
            assert page.locator('.nav-about').evaluate('el => getComputedStyle(el).color') == 'rgb(255, 255, 255)'
            assert page.locator('.nav-wrap').evaluate("el => getComputedStyle(el, '::before').backgroundColor") == 'rgba(16, 21, 53, 0.94)'
            if width == 1440 and route != '/':
                page.screenshot(path='/tmp/ingenrx-header-boundary.png')
            # Small reversals near the entry boundary should not flicker back to white links.
            page.evaluate('(y) => window.scrollTo({top:y,behavior:"instant"})', hero_bottom-header_bottom-100)
            assert page.locator('.site-header').evaluate("el => el.classList.contains('is-scrolled')")
            page.evaluate('window.scrollTo({top:0,behavior:"instant"})')
            page.wait_for_function("!document.querySelector('.site-header').classList.contains('is-scrolled')")
            # Restoring a page in the content area must also restore the opaque header.
            page.evaluate('(y) => window.scrollTo({top:y,behavior:"instant"})', hero_bottom+100)
            page.reload(wait_until='networkidle')
            page.wait_for_function("document.querySelector('.site-header').classList.contains('is-scrolled')")
    print('Header contrast at the hero boundary, fast scroll, reversals, and reload passed on desktop and mobile.')
    page.set_viewport_size({'width':1440,'height':1000})
    response = page.goto('http://localhost:4173/', wait_until='networkidle')
    page.screenshot(path='/tmp/ingenrx-desktop.png', full_page=True)
    print('Home HTTP:', response.status, 'title:', page.title())
    assert page.locator('.breadcrumbs').count() == 0
    assert page.locator('.brand').inner_text() == ''
    assert not page.locator('.site-header').evaluate("el => el.classList.contains('is-scrolled')")
    initial_header = page.locator('.nav-wrap').bounding_box()
    page.evaluate("window.scrollTo({top:document.querySelector('.immersive-hero').offsetHeight + 20,behavior:'instant'})")
    page.wait_for_function("document.querySelector('.site-header').classList.contains('is-scrolled')")
    scrolled_header = page.locator('.nav-wrap').bounding_box()
    assert initial_header == scrolled_header, 'Header must not move or resize while scrolling'
    page.evaluate("window.scrollTo({top:0,behavior:'instant'})")
    page.wait_for_function("!document.querySelector('.site-header').classList.contains('is-scrolled')")
    for name in ('Services', 'Industries', 'Our Projects', 'Insights'):
        dropdown = page.locator('.nav-dropdown').filter(has=page.locator('summary', has_text=name))
        dropdown.locator('summary').hover()
        dropdown.locator('.nav-item').first.wait_for(state='visible')
        assert dropdown.locator('.nav-item').first.is_visible()
        assert page.locator('.nav-dropdown[open]').count() == 1
        panel = dropdown.locator('.nav-panel').bounding_box()
        trigger = dropdown.bounding_box()
        expected_left = max(16, min(trigger['x'] - 16, 1440 - panel['width'] - 16))
        assert abs(panel['x'] - expected_left) < 2, 'Dropdown must align to its trigger and stay on-screen'
        dropdown.locator('.nav-item').first.hover()
        assert dropdown.locator('.nav-item').first.is_visible(), 'Menu must stay open while entering the panel'
        page.keyboard.press('Escape')
        assert page.locator('.nav-dropdown[open]').count() == 0
        page.mouse.move(20, 400)
    keyboard_dropdown = page.locator('.nav-dropdown').first
    keyboard_dropdown.locator('summary').focus()
    page.keyboard.press('Enter')
    keyboard_dropdown.locator('.nav-item').first.wait_for(state='visible')
    page.keyboard.press('Escape')
    print('Header scroll states, stable geometry, and navigation dropdowns passed.')
    for width in (320, 390, 768, 1024, 1440):
        page.set_viewport_size({'width':width, 'height':844})
        assert page.evaluate('document.documentElement.scrollWidth') <= width, f'Home overflow at {width}'
        assert page.locator('.immersive-hero').bounding_box()['height'] >= 844, f'Hero leaves a white strip at {width}'
        for tab in page.get_by_role('tab').all():
            tab.click()
            assert tab.get_attribute('aria-selected') == 'true'
            assert page.evaluate('document.documentElement.scrollWidth') <= width, f'Hero overflow at {width}'
        page.get_by_role('tab').first.click()
    page.get_by_role('tab').first.focus()
    page.keyboard.press('ArrowRight')
    assert page.locator('#hero-tab-digital').get_attribute('aria-selected') == 'true'
    assert page.locator('#hero-service-link').get_attribute('href') == '/services/digital-transformation/'
    page.keyboard.press('End')
    assert page.locator('#hero-tab-ai').get_attribute('aria-selected') == 'true'
    page.get_by_role('tab').first.click()
    page.locator('.capability summary').nth(1).click()
    assert page.locator('.capability[open]').count() == 1
    assert page.locator('.capability').nth(1).get_attribute('open') is not None
    page.locator('.capability summary').first.click()
    print('Hero tabs, keyboard controls, and exclusive service accordions passed.')
    page.set_viewport_size({'width':390,'height':844})
    page.evaluate('document.activeElement.blur(); window.scrollTo({top:0,behavior:"instant"})')
    page.screenshot(path='/tmp/ingenrx-mobile.png', full_page=True)
    page.get_by_role('button', name='Open navigation').click()
    page.locator('.nav-dropdown > summary').filter(has_text='Services').click()
    page.get_by_role('navigation').get_by_role('link', name='Process Mapping', exact=True).click()
    assert page.url.endswith('/services/process-mapping/')
    submissions = []
    pending_requests = []
    def inquiry_response(route):
        if route.request.method == 'GET':
            route.fulfill(json={'available': True})
            return
        submissions.append(route.request.post_data_json)
        if len(submissions) == 1:
            route.fulfill(status=502, json={'message': 'Please try again or email us directly.'})
        else:
            pending_requests.append(route)
    page.route('**/api/inquiry/', inquiry_response)
    page.goto('http://localhost:4173/contact/')
    page.get_by_label('Name', exact=True).fill('Test visitor')
    page.get_by_label('Work email').fill('test@example.com')
    page.get_by_label('Organization', exact=True).fill('Example company')
    page.get_by_label('What would you like help with?').fill('We want to simplify onboarding.')
    button = page.get_by_role('button', name='Send inquiry', exact=True)
    status = page.locator('#inquiry-status')
    button.click()
    status.get_by_text('Please try again or email us directly.').wait_for()
    assert page.get_by_label('Organization').input_value() == 'Example company'
    fallback = page.get_by_role('link', name='Open in email app')
    assert fallback.is_visible()
    assert fallback.get_attribute('href').startswith('mailto:contact@ingenrx.com?')
    with page.expect_request(lambda request: request.method == 'POST' and '/api/inquiry/' in request.url):
        button.click()
    page.get_by_role('button', name='Sending…').wait_for()
    assert page.get_by_role('button', name='Sending…').is_disabled()
    assert status.inner_text() == ''
    assert page.locator('#inquiry-confirmation').is_hidden()
    pending_requests[0].fulfill(status=200, json={'message': 'Thanks. We’ve received your inquiry.'})
    page.get_by_role('heading', name='Thank you for reaching out.').wait_for()
    assert page.locator('#inquiry-inputs').is_hidden()
    assert page.locator('#contact-email').get_attribute('href') == 'mailto:contact@ingenrx.com'
    assert submissions[0] == submissions[1]
    assert submissions[1]['organization'] == 'Example company'
    assert submissions[1]['email'] == 'test@example.com'
    assert fallback.is_hidden()
    page.get_by_role('button', name='Send another inquiry').click()
    assert page.get_by_label('Organization').input_value() == ''
    page.unroute('**/api/inquiry/', inquiry_response)
    print('Mobile navigation, inquiry submission, retry, and field reset passed.')
    pages = list(Path('dist').rglob('index.html'))
    for file in pages:
        route = '/' + str(file.parent.relative_to('dist')).replace('.', '').strip('/')
        page.goto('http://localhost:4173'+route+'/', wait_until='domcontentloaded')
        assert page.locator('h1').count() == 1, route
        assert page.locator('.breadcrumbs').count() == 0, route
        assert page.evaluate('document.documentElement.scrollWidth') <= 390, f'Overflow: {route}'
    assert not errors, errors
    print(f'All {len(pages)} pages passed mobile overflow and heading checks; no JavaScript errors.')
    rotation = browser.new_page(viewport={'width':1440,'height':900}, reduced_motion='no-preference')
    rotation.clock.install()
    rotation.goto('http://localhost:4173/', wait_until='networkidle')
    photos = rotation.locator('.hero-photograph')
    assert photos.count() == 3
    assert photos.evaluate_all('images => new Set(images.map(image => image.currentSrc)).size') == 3
    assert photos.evaluate_all('images => images.every(image => image.complete && image.naturalWidth > 0)')
    def active_photo():
        return rotation.locator('.hero-photograph.is-current').get_attribute('data-hero-photo')
    def active_slide():
        return rotation.locator('.hero-tab[aria-selected=true]').get_attribute('data-slide')
    assert active_slide() == 'business'
    assert active_photo() == 'business'
    for expected in ('digital', 'ai', 'business'):
        rotation.clock.run_for(6100)
        assert active_slide() == expected, 'Hero should cycle every six seconds'
        assert active_photo() == expected, 'Hero image should follow the active slide'
    assert rotation.locator('.hero-playback').count() == 0
    rotation.locator('#hero-tab-ai').click()
    assert active_photo() == 'ai'
    rotation.clock.run_for(13000)
    assert active_slide() == 'ai', 'Interaction with the tabs must pause rotation'
    rotation.mouse.move(10, 10)
    rotation.evaluate('document.activeElement.blur()')
    rotation.clock.run_for(6200)
    assert active_slide() == 'business'
    rotation.evaluate("document.querySelector('.intro-editorial').scrollIntoView({behavior:'instant'})")
    rotation.clock.run_for(100)
    stopped_at = active_slide()
    rotation.clock.run_for(13000)
    assert active_slide() == stopped_at, 'Off-screen hero must not rotate'
    rotation.emulate_media(reduced_motion='reduce')
    rotation.evaluate("window.scrollTo({top:0,behavior:'instant'})")
    rotation.clock.run_for(13000)
    assert active_slide() == stopped_at
    rotation.close()
    print('Six-second hero cycling, manual selection, off-screen pause, and reduced motion passed.')
    browser.close()
