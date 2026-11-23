from playwright.sync_api import sync_playwright
from pathlib import Path

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={'width':1440,'height':1000}, device_scale_factor=1)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    response = page.goto('http://localhost:4173/', wait_until='networkidle')
    page.screenshot(path='/tmp/ingenrx-desktop.png', full_page=True)
    print('Home HTTP:', response.status, 'title:', page.title())
    assert page.locator('.breadcrumbs').count() == 0
    for width in (320, 390, 768, 1024, 1440):
        page.set_viewport_size({'width':width, 'height':844})
        assert page.evaluate('document.documentElement.scrollWidth') <= width, f'Home overflow at {width}'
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
    page.get_by_role('navigation').get_by_role('link', name='Services', exact=True).click()
    assert page.url.endswith('/services/')
    page.goto('http://localhost:4173/contact/')
    page.get_by_label('Name', exact=True).fill('Test visitor')
    page.get_by_label('Work email').fill('test@example.com')
    page.get_by_label('Organization', exact=True).fill('Example company')
    page.get_by_label('What would you like help with?').fill('We want to simplify onboarding.')
    page.get_by_role('button', name='Prepare inquiry', exact=True).click()
    assert page.locator('#form-result').is_visible()
    with page.expect_download() as info:
        page.get_by_role('button', name='Download inquiry').click()
    assert info.value.suggested_filename == 'INGENrx-inquiry.txt'
    print('Mobile navigation and contact inquiry download passed.')
    for file in Path('dist').rglob('index.html'):
        route = '/' + str(file.parent.relative_to('dist')).replace('.', '').strip('/')
        page.goto('http://localhost:4173'+route+'/', wait_until='domcontentloaded')
        assert page.locator('h1').count() == 1, route
        assert page.locator('.breadcrumbs').count() == 0, route
        assert page.evaluate('document.documentElement.scrollWidth') <= 390, f'Overflow: {route}'
    assert not errors, errors
    print('All 29 pages passed mobile overflow and heading checks; no JavaScript errors.')
    browser.close()
