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
    for width in (390, 768, 1440):
        page.set_viewport_size({'width':width, 'height':844})
        assert page.evaluate('document.documentElement.scrollWidth') <= width, f'Home overflow at {width}'
    page.set_viewport_size({'width':390,'height':844})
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
        assert page.evaluate('document.documentElement.scrollWidth') <= 390, f'Overflow: {route}'
    assert not errors, errors
    print('All 29 pages passed mobile overflow and heading checks; no JavaScript errors.')
    browser.close()
