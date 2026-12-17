from pathlib import Path
import re, html, json
import os
from urllib.parse import urlsplit
import shutil
from design import home_opening

ROOT = Path(__file__).parent
OUT = ROOT / 'dist'
SITE_URL = os.environ.get('SITE_URL', 'https://www.ingenrx.com').rstrip('/')
origin = urlsplit(SITE_URL)
if origin.scheme != 'https' or not origin.hostname or origin.path or origin.query or origin.fragment or origin.username:
    raise SystemExit('SITE_URL must be an HTTPS origin, such as https://www.ingenrx.com.')

def analytics_script_path():
    raw_config = os.environ.get('VERCEL_OBSERVABILITY_CLIENT_CONFIG') or ''
    try:
        config = json.loads(raw_config or '{}')
        analytics = config.get('analytics') or {}
        automatic = analytics.get('scriptSrc')
    except (ValueError, AttributeError):
        automatic = None
    override = os.environ.get('ANALYTICS_SCRIPT_PATH')
    for candidate in (override, automatic):
        if not isinstance(candidate, str) or not candidate.strip():
            continue
        try:
            url = urlsplit(candidate.strip())
        except ValueError:
            continue
        same_origin = not (url.scheme or url.netloc) or (url.scheme, url.netloc) == (origin.scheme, origin.netloc)
        if same_origin and not url.fragment and re.fullmatch(r'/(?:[a-zA-Z0-9_.-]+/)+script\.js', url.path) and not any(part in ('.', '..') for part in url.path.split('/')):
            return url.path + ('?' + url.query if url.query else '')
    # Vercel provides a documented compatibility route after Web Analytics is enabled.
    # Optional analytics configuration must not prevent the website from building.
    if os.environ.get('VERCEL') == '1' or raw_config or override:
        return '/_vercel/insights/script.js'
    return ''

ANALYTICS_SCRIPT_PATH = analytics_script_path()
shutil.copytree(ROOT / 'assets', OUT / 'assets', dirs_exist_ok=True)
esc = html.escape
lines = (ROOT / 'content/website-copy.txt').read_text().splitlines()
pages = []
for i, line in enumerate(lines):
    if line.startswith('/'):
        route = line.split('  •')[0].strip()
        fields = dict(part.split(': ', 1) for part in line.split('  •  ')[1:])
        title = fields.get('SEO title', lines[i-1] + ' | INGENrx')
        end = next((j-1 for j in range(i+1, len(lines)) if lines[j].startswith('/')), len(lines))
        body = lines[i+1:end]
        if 'Shared footer' in body: body = body[:body.index('Shared footer')]
        pages.append(dict(path=route, name=lines[i-1], title=title, description=fields.get('SEO description', ''), lines=body))
by_path = {p['path']: p for p in pages}
services = [p for p in pages if p['path'].startswith('/services/') and p['path'].count('/') == 2]
industries = [p for p in pages if p['path'].startswith('/industries/') and 'business-functions' not in p['path']]
projects = [p for p in pages if p['path'].startswith('/project-examples/')]
case_studies = []
for study in json.loads((ROOT / 'content/case-studies.json').read_text()):
    case_studies.append(dict(
        path='/project-examples/' + study['slug'],
        name=study['name'],
        title=study.get('seo_title', study['name'] + ' Case Study | INGENrx'),
        lines=[study['name'], study['summary']],
        study=study,
    ))
icons = {
 'digital': '<rect x="4" y="5" width="24" height="18" rx="2"/><path d="M4 11h24M11 28h10M16 23v5"/>',
 'process': '<rect x="3" y="4" width="9" height="9" rx="2"/><rect x="20" y="20" width="9" height="9" rx="2"/><path d="M12 8h7a5 5 0 0 1 5 5v7M8 13v11h12"/>',
 'ai': '<path d="M16 3v5m0 16v5M3 16h5m16 0h5M7 7l4 4m10 10 4 4M7 25l4-4M21 11l4-4"/><rect x="9" y="9" width="14" height="14" rx="5"/><circle cx="16" cy="16" r="2"/>',
 'globe': '<circle cx="16" cy="16" r="13"/><ellipse cx="16" cy="16" rx="6" ry="13"/><path d="M3 16h26M5 9h22M5 23h22"/>',
 'life-sciences': '<path d="M11 4h10m-8 0v8L5.5 24a2.5 2.5 0 0 0 2.1 4h16.8a2.5 2.5 0 0 0 2.1-4L19 12V4M9 19h14"/><circle cx="15" cy="24" r="1"/>',
 'legal': '<path d="M16 4v24m-6 0h12M5 9h22M7 9 2.5 19h9L7 9Zm18 0-4.5 10h9L25 9ZM2.5 19a4.5 4.5 0 0 0 9 0m9 0a4.5 4.5 0 0 0 9 0"/>',
 'consumer-goods-retail': '<path d="M6 10h20l2 18H4l2-18Zm5 4V9a5 5 0 0 1 10 0v5"/>',
 'government': '<path d="M3 11 16 4l13 7H3Zm2 17h22M3 30h26M7 14v11m6-11v11m6-11v11m6-11v11"/>',
 'professional-services': '<rect x="3" y="9" width="26" height="18" rx="2"/><path d="M11 9V6a1 1 0 0 1 1-1h8a1 1 0 0 1 1 1v3M3 16l10 3m6 0 10-3"/><rect x="13" y="16" width="6" height="5" rx="1"/>',
 'information-technology': '<rect x="4" y="5" width="24" height="9" rx="2"/><rect x="4" y="18" width="24" height="9" rx="2"/><path d="M8 9.5h2m-2 13h2m9-13h5m-5 13h5"/>'
}
def icon(kind='digital'): return '<svg viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.4" aria-hidden="true">'+icons[kind]+'</svg>'
def a(label, path, cls='button'): return f'<a class="{cls}" href="{path}">{esc(label)}</a>'
def service_photo(path):
    name = path.rsplit('/', 1)[-1]
    return {'digital-transformation': 'hero-digital', 'ai-enablement-adoption': 'hero-ai'}.get(name, name)

def heading_id(title):
    return re.sub(r'[^a-z0-9]+', '-', title.lower()).strip('-')

def button_path(label):
    key=label.lower().removeprefix('explore ')
    if 'discovery' in key: return '/contact/'
    if 'support for your team' in key: return '/industries/business-functions/'
    for p in pages:
        if p['name'].lower()==key or (key=='ai enablement' and 'ai-enablement' in p['path']): return p['path'].rstrip('/')+'/'
    return '/services/'
def nav(path):
    def links(items):
        return ''.join(a(label, url, 'nav-item') for label, url in items)
    def dropdown(label, content, wide=False):
        return '<details class="nav-dropdown" name="header-navigation"><summary>'+label+'<span class="nav-chevron" aria-hidden="true"></span></summary><div class="nav-panel'+(' nav-panel-wide' if wide else '')+'">'+content+'</div></details>'
    service_links = [(p['name'], p['path']+'/') for p in services]
    digital_links = [(p['name'], p['path']+'/') for p in pages if p['path'].startswith('/services/digital-transformation/')]
    service_menu = '<div><span class="nav-group-label">TRANSFORMATION SERVICES</span>'+links(service_links + [('All services', '/services/')])+'</div><div><span class="nav-group-label">DIGITAL PRODUCTS & CHANNELS</span>'+links(digital_links)+'</div>'
    industry_menu = links([('All industries', '/industries/')] + [(p['name'], p['path']+'/') for p in industries] + [('Support by business function', '/industries/business-functions/')])
    project_menu = links([('All projects', '/project-examples/')] + [(p['name'], p['path']+'/') for p in case_studies + projects])
    insight_headings = [line.removeprefix('## ') for line in by_path['/insights']['lines'] if line.startswith('## ')]
    insight_menu = links([('All insights', '/insights/')] + [(heading, '/insights/#' + heading_id(heading)) for heading in insight_headings])
    return '''<a class="skip" href="#main">Skip to content</a><header class="site-header"><div class="container nav-wrap"><a class="brand" href="/" aria-label="INGENrx home"><img class="brand-original" src="/assets/logo.svg" alt="INGENrx Consulting" width="53" height="64"><img class="brand-reversed" src="/assets/logo.svg" alt="" aria-hidden="true" width="53" height="64"></a><button class="menu-toggle" aria-expanded="false" aria-controls="primary-nav" aria-label="Open navigation"><span></span><span></span></button><nav id="primary-nav" aria-label="Main navigation">'''+a('About','/about/','nav-about')+dropdown('Services',service_menu,True)+dropdown('Industries',industry_menu)+dropdown('Our Projects',project_menu)+dropdown('Insights',insight_menu)+a("Let’s talk",'/contact/','button nav-cta')+'</nav></div></header>'
def footer():
    groups = [
        ('Digital solutions', [
            ('Digital transformation', '/services/digital-transformation/'),
            ('Web development', '/services/digital-transformation/web-development/'),
            ('Mobile app development', '/services/digital-transformation/mobile-app-development/'),
            ('Product management', '/services/digital-transformation/product-management-development/'),
            ('eCommerce development', '/services/digital-transformation/ecommerce/'),
            ('Digital marketing & SEO', '/services/digital-transformation/digital-marketing-seo/'),
        ]),
        ('Business consulting', [
            ('Process mapping', '/services/process-mapping/'),
            ('Process improvement', '/services/process-improvement/'),
            ('AI enablement & adoption', '/services/ai-enablement-adoption/'),
            ('IT infrastructure', '/services/infrastructure-optimization/'),
            ('Program & project management', '/services/program-project-management/'),
            ('ESG reporting', '/services/esg-reporting/'),
        ]),
        ('Company', [
            ('About us', '/about/'),
            ('Our services', '/services/'),
            ('Industries', '/industries/'),
            ('Our projects', '/project-examples/'),
            ('Insights', '/insights/'),
            ('Contact us', '/contact/'),
        ]),
    ]
    navigation = ''.join(
        '<div class="footer-links"><h2>'+esc(label)+'</h2><ul>'+
        ''.join('<li>'+a(name,url,'')+'</li>' for name,url in links)+'</ul></div>'
        for label,links in groups
    )
    return f'''<footer class="site-footer">
    <div class="container">
        <div class="footer-main">
            <div class="footer-identity">
                <a class="footer-brand" href="/" aria-label="INGENrx Consulting home">INGEN<span>rx</span><small>CONSULTING</small></a>
                <p>Digital product development, process improvement and AI consulting.</p>
                <a class="footer-email" href="mailto:contact@ingenrx.com">contact@ingenrx.com</a>
                <a class="footer-social" href="https://www.linkedin.com/company/ingenrx/home/"><span class="footer-social-icon" aria-hidden="true">in</span>LinkedIn</a>
            </div>
            <nav class="footer-navigation" aria-label="Footer navigation">{navigation}</nav>
        </div>
        <div class="footer-bottom">
            <span>© 2026 INGENrx Consulting LLC</span>
            <span class="footer-presence">United States · Canada · India</span>
            <div class="footer-legal">
                <a href="/privacy/">Privacy Policy</a>
                <button class="privacy-preferences" type="button" hidden>Privacy preferences</button>
            </div>
        </div>
    </div>
</footer>'''
def cta(): return '''<section class="closing"><div class="container closing-inner"><div><h2>Where should<br>we start<span>?</span></h2></div><div><p>Tell us what you want to improve or build. We’ll discuss the outcome, what’s getting in the way, and where it makes sense to start.</p>'''+a('Request a discovery call','/contact/','button white')+'</div></div></section>'
def project_cards():
    cards = []
    for page in projects:
        photo = esc(page['path'].rsplit('/', 1)[-1])
        cards.append(f'''<a class="project-card case-card example-card" href="{esc(page['path'])}/">
            <img class="project-photo" src="/assets/{photo}.webp" alt="" loading="lazy" decoding="async">
            <div class="case-card-body">
                <h3>{esc(page['name'])}</h3>
                <p>{esc(page['lines'][0])}</p>
                <span class="text-link">View project</span>
            </div>
        </a>''')
    return '<div class="project-grid">' + ''.join(cards) + '</div>'

def case_cards():
    cards = []
    for page in case_studies:
        study = page['study']
        cards.append(f'''<a class="project-card case-card" href="{esc(page['path'])}/">
            <img class="project-photo" src="/assets/{esc(study['slug'])}.webp" alt="" loading="lazy" decoding="async">
            <div class="case-card-body">
                <p class="case-category">{esc(study['category'])}</p>
                <h3>{esc(study['name'])}</h3>
                <p>{esc(study['summary'])}</p>
            </div>
            <div class="case-card-result">
                <strong>{esc(study['highlight'])}</strong>
                <p>{esc(study['highlight_note'])}</p>
                <span class="text-link">Read case study</span>
            </div>
        </a>''')
    return '<div class="project-grid">' + ''.join(cards) + '</div>'

def projects_index(page):
    return intro(page)[0] + f'''<section class="section"><div class="container">
        <div class="section-heading">
            <h2>Selected project work</h2>
        </div>
        {case_cards()}
        </div></section><section class="section case-examples"><div class="container">
        <div class="section-heading">
            <h2>More client projects</h2>
        </div>
        {project_cards()}</div></section>''' + cta()

def case_detail(page):
    study = page['study']
    related = by_path[study['related_service']]
    deliverables = ''.join('<li>' + esc(item) + '</li>' for item in study['deliverables'])
    workflow = ''.join(f'<li><h3>{esc(title)}</h3><p>{esc(description)}</p></li>' for title, description in study['workflow'])
    measures = ''.join(f'<dt>{esc(title)}</dt><dd>{esc(description)}</dd>' for title, description in study['measures'])
    return f'''<section class="page-intro service-hero case-hero">
        <div class="container service-hero-grid">
            <div>
                <p class="service-name">{esc(study['category'])}</p>
                <h1>{esc(study['name'])}</h1>
                <p>{esc(study['summary'])}</p>
            </div>
            <img src="/assets/{esc(study['slug'])}.webp" alt="" fetchpriority="high">
        </div>
    </section>
    <section class="section"><div class="container article-layout case-detail">
        <aside class="case-sidebar">
            <div class="case-card-result">
                <strong>{esc(study['highlight'])}</strong>
                <p>{esc(study['highlight_note'])}</p>
            </div>
            {a('View all projects', '/project-examples/', 'text-link')}
        </aside>
        <article>
            <h2>The challenge</h2><p>{esc(study['challenge'])}</p>
            <h2>What we delivered</h2><p>{esc(study['delivery'])}</p>
            <ul class="case-deliverables">{deliverables}</ul>
            <h2>What changed</h2><p>{esc(study['outcome'])}</p>
        </article>
    </div></section>
    <section class="section case-examples" aria-labelledby="case-workflow"><div class="container">
        <h2 id="case-workflow">How it works</h2>
        <ol class="service-output-grid">{workflow}</ol>
    </div></section>
    <section class="section" aria-labelledby="case-measures"><div class="container service-section-grid">
        <div>
            <h2 id="case-measures">Planning a similar project?</h2>
            <p class="case-takeaway">{esc(study['project_takeaway'])}</p>
            {a('Explore ' + related['name'].lower(), related['path'] + '/', 'text-link')}
        </div>
        <div>
            <h3>What to measure</h3>
            <dl class="case-measures">{measures}</dl>
        </div>
    </div></section>''' + cta()
def home():
    industry_examples = [
        ('Life sciences', '/industries/life-sciences/', 'Coordinate quality reviews and track the approvals and evidence a change needs.'),
        ('Consumer goods and retail', '/industries/consumer-goods-retail/', 'Connect what shoppers see at checkout with inventory, fulfillment, and returns.'),
        ('Professional services', '/industries/professional-services/', 'Reduce the time it takes to move from a signed agreement to client kickoff.'),
    ]
    industry_links = ''.join(
        f'<li>{a(name, path, "text-link")}<p>{esc(summary)}</p></li>'
        for name, path, summary in industry_examples
    )
    delivery_steps = [
        ('Agree on the outcome', 'Define the work to improve, the person who owns the decision, and the baseline you’ll compare against.'),
        ('See how it works today', 'Follow a real request or user journey. Talk to the people who do the work and review the tools and data they rely on.'),
        ('Test a focused change', 'Put a prototype, pilot workflow, or first release in front of the people who will use it. Review what worked and where they got stuck.'),
        ('Prepare for handover', 'Check the agreed measures, clear the launch issues, and give the people taking over the instructions and ownership they need.'),
    ]
    steps = ''.join(
        f'<div><span class="step-mark" aria-hidden="true"></span><h3>{title}</h3><p>{description}</p></div>'
        for title, description in delivery_steps
    )
    return home_opening(a, icon, by_path) + f'''<section class="section"><div class="container">
        <div class="section-heading"><div><h2>Selected project work</h2></div><div>
            <p>See what we built for application tracking, online sales, and member bookings, and what changed after launch.</p>
            {a('View all projects', '/project-examples/', 'text-link')}
        </div></div>
        {case_cards()}
    </div></section>
    <section class="industry-section">
        <div class="industry-photo"><img src="/assets/stock-industries.webp" width="1440" height="960" alt="Glass-walled meeting room in a modern office" loading="lazy" decoding="async"></div>
        <div class="industry-copy">
            <h2>How the work varies by industry</h2>
            <p>We start with your customers, current systems, and the decisions your team makes every day. That helps us choose a project that fits how you operate.</p>
            <ul class="industry-examples">{industry_links}</ul>
            {a('Explore all industries', '/industries/', 'text-link')}
        </div>
    </section>
    <section class="section approach"><div class="container">
        <div class="section-heading"><div><h2>From assessment to rollout</h2></div>{a('How we work', '/about/', 'text-link')}</div>
        <div class="steps">{steps}</div>
    </div></section>''' + cta()
def intro(p):
    ls=p['lines']; heading=ls[0]; desc=ls[1] if len(ls)>1 and not ls[1].startswith('Buttons') and '  ' not in ls[1] else ''
    if p['path'].startswith('/project-examples/') and 'study' not in p:
        heading=p['name']; desc=ls[0]
    return '<section class="page-intro"><div class="container"><h1>'+esc(heading)+'</h1>'+('<p>'+esc(desc)+'</p>' if desc else '')+'</div><div class="intro-shape" aria-hidden="true"></div></section>', desc
def collection(p, items):
    head,_=intro(p)
    cards=''
    for item in items:
        detail=next((l.split('  ',1)[1] for l in p['lines'] if '  ' in l and l.split('  ',1)[0].lower()==item['name'].lower()),item['lines'][0])
        industry = p['path'] == '/industries'
        photo = item['path'].rsplit('/', 1)[-1] if industry else service_photo(item['path'])
        symbol = f'<span class="directory-icon">{icon(photo)}</span>' if industry else ''
        cards+=f'''<a class="directory-card photo-directory-card" href="{item['path']}/">
            <img class="directory-photo" src="/assets/{photo}.webp" alt="" loading="lazy" decoding="async">
            <div class="directory-card-copy"><h2>{symbol}{esc(item['name'])}</h2><p>{esc(detail)}</p></div>
        </a>'''
    more=''
    if p['path']=='/industries': more='<div class="callout"><h2>Start with your team.</h2><p>Find support for Marketing, Sales, HR, Procurement, Compliance, IT, and Operations.</p>'+a('Support by business function','/industries/business-functions/')+'</div>'
    if p['path']=='/services':
        more = '''<div class="service-engagements"><h2>How an engagement can start</h2><div class="steps">
            <div><h3>Assess an opportunity</h3><p>Bring a workflow that keeps slowing down or a product idea you want to test. We review the evidence and help you choose the first change worth making.</p></div>
            <div><h3>Deliver a defined project</h3><p>Start with a clear outcome, such as launching a storefront or piloting a new approval workflow. We agree on scope, review working versions with your team, and plan the handover.</p></div>
            <div><h3>Coordinate a larger change</h3><p>When several teams share the work, we help sponsors manage dependencies, make decisions, and prepare each team for rollout.</p></div>
        </div></div>'''
    return head+'<section class="section"><div class="container"><div class="directory-grid">'+cards+'</div>'+more+'</div></section>'+cta()

def service_detail(page):
    heading, description, *body = page['lines']
    sections = {}
    related = []
    for line in body:
        if line.startswith('## '):
            section = []
            sections[line.removeprefix('## ')] = section
        elif line.startswith('Buttons  '):
            related = line.removeprefix('Buttons  ').split('  •  ')
        elif line:
            section.append(line)

    path = page['path']
    photo = service_photo(path)

    def items(title, link_services=False):
        result = []
        for line in sections[title]:
            name, description = line.split('  ', 1)
            service = next((entry for entry in pages if entry['name'].lower() == name.lower()), None) if link_services else None
            label = a(name, service['path'] + '/', 'service-scope-link') if service else esc(name)
            result.append(f'<li><h3 id="{heading_id(name)}">{label}</h3><p>{esc(description)}</p></li>')
        return ''.join(result)

    example = ''.join(f'<p>{esc(line)}</p>' for line in sections['What this can look like'])
    project = next((case for case in case_studies if case['study']['related_service'] == path), None)
    proof = a(f'Read the {project["name"]} case study', project['path'] + '/', 'text-link') if project else ''
    related_links = ''.join(a(label, button_path(label), 'text-link') for label in related)
    return f'''<section class="page-intro service-hero">
        <div class="container service-hero-grid">
            <div>
                <p class="service-name">{esc(page['name'])}</p>
                <h1>{esc(heading)}</h1>
                <p>{esc(description)}</p>
                <div class="actions">{a('Request a discovery call', '/contact/', 'button white')}
                    {a('See what you get', '#what-you-get', 'text-link')}</div>
            </div>
            <img src="/assets/{photo}.webp" alt="" fetchpriority="high" decoding="async">
        </div>
    </section>
    <section class="section service-deliverables" aria-labelledby="what-you-get"><div class="container">
        <h2 id="what-you-get">What you get</h2>
        <ul class="service-output-grid">{items('What you get')}</ul>
    </div></section>
    <section class="section service-scope" aria-labelledby="what-we-do"><div class="container service-section-grid">
        <h2 id="what-we-do">What we do</h2>
        <ul class="service-detail-list">{items('What we do', link_services=True)}</ul>
    </div></section>
    <section class="section service-process" aria-labelledby="how-we-deliver"><div class="container">
        <h2 id="how-we-deliver">How we deliver</h2>
        <ol class="service-output-grid">{items('How we deliver')}</ol>
    </div></section>
    <section class="section service-example" aria-labelledby="service-example-title"><div class="container service-section-grid">
        <h2 id="service-example-title">What this can look like</h2>
        <div>{example}{proof}</div>
    </div></section>
    <section class="section" aria-labelledby="service-questions"><div class="container service-section-grid">
        <h2 id="service-questions">Common questions</h2>
        <div><ul class="service-detail-list">{items('Common questions')}</ul>
        <div class="service-related">{related_links}{a('View all services', '/services/', 'text-link')}</div></div>
    </div></section>''' + cta()

def detail(p):
    head,desc=intro(p); body=[]; cards=[]
    privacy = p['path']=='/privacy'
    def flush():
        if cards: body.append('<div class="detail-cards">'+''.join(cards)+'</div>'); cards.clear()
    start=1 if p['path'].startswith('/project-examples/') else (2 if desc else 1)
    for line in p['lines'][start:]:
        if line.startswith('Buttons'):
            flush()
            links = [label for label in line.removeprefix('Buttons  ').split('  •  ') if label != 'Book a discovery call']
            if links:
                body.append('<div class="actions">' + ''.join(a(label, button_path(label), 'text-link') for label in links) + '</div>')
        elif '  ' in line:
            label,text=line.split('  ',1)
            target=next((x['path']+'/' for x in pages if x['name'].lower()==label.lower()),None)
            cards.append('<div class="detail-card"><h3>'+esc(label)+'</h3><p>'+esc(text)+'</p>'+(a('Explore '+label.lower(),target,'text-link') if target else '')+'</div>')
        elif line.startswith('## ') or (len(line)<65 and not line.endswith('.')):
            heading = line.removeprefix('## ')
            flush(); body.append('<h2 id="'+heading_id(heading)+'">'+esc(heading)+'</h2>')
        else:
            flush()
            paragraph = esc(line)
            if privacy:
                paragraph = paragraph.replace('contact@ingenrx.com', '<a href="mailto:contact@ingenrx.com">contact@ingenrx.com</a>')
            css = ' class="policy-date"' if privacy and line.startswith('Last updated ') else ''
            body.append('<p'+css+'>'+paragraph+'</p>')
    flush()
    toc = [line.removeprefix('## ') for line in p['lines'] if line.startswith('## ')]
    sidebar = ''
    if toc:
        sidebar = '<aside class="article-toc"><nav aria-label="On this page"><p>On this page</p><ul>' + ''.join(
            '<li>' + a(heading, '#' + heading_id(heading), '') + '</li>' for heading in toc
        ) + '</ul></nav></aside>'
    layout = 'article-layout' if sidebar else 'article-layout article-layout-single'
    section_class = 'section privacy-policy' if privacy else 'section'
    return head+'<section class="'+section_class+'"><div class="container '+layout+'">'+sidebar+'<article>'+''.join(body)+'</article></div></section>'+('' if privacy else cta())
def contact(p):
    head,_ = intro(p)
    email = esc(next(line.removeprefix('Email  ') for line in p['lines'] if line.startswith('Email  ')))
    return head + f'''<section class="section"><div class="container contact-layout">
        <div>
            <h2>Let’s talk about your project</h2>
            <p>Tell us what you want to improve, who it affects, and what you’ve tried so far. On the first call, we can discuss where to begin, what we’d need from your team, and how to tell if the work is helping.</p>
            <div class="contact-detail"><h3>Email us</h3><p><a class="text-link" id="contact-email" href="mailto:{email}">{email}</a></p></div>
            <div class="contact-detail"><h3>Our presence</h3><p>United States · Canada · India</p></div>
            <a id="booking-link" class="button" hidden>Book a discovery call</a>
        </div>
        <form id="contact-form" action="/api/inquiry/" method="post" hidden>
            <div id="inquiry-inputs">
                <h2>Send us an inquiry</h2>
                <p>Tell us about your project. We’ll follow up at the email address you provide.</p>
                <fieldset class="inquiry-fields">
                    <legend class="visually-hidden">Project inquiry</legend>
                    <div class="form-row">
                        <label>Name<input name="name" autocomplete="name" maxlength="120" required></label>
                        <label>Work email<input name="email" type="email" autocomplete="email" maxlength="254" required></label>
                    </div>
                    <label>Organization<input name="organization" autocomplete="organization" maxlength="160" required></label>
                    <label>What would you like help with?<textarea name="message" rows="5" maxlength="4000" required></textarea></label>
                    <div hidden><label>Website<input name="website" autocomplete="off" tabindex="-1"></label></div>
                    <button class="button" type="submit">Send inquiry</button>
                </fieldset>
                <p id="inquiry-status" class="inquiry-status" role="status"></p>
                <a class="text-link" id="inquiry-email-fallback" hidden>Open in email app</a>
            </div>
            <section class="inquiry-confirmation" id="inquiry-confirmation" hidden aria-labelledby="inquiry-thanks">
                <span class="inquiry-check" aria-hidden="true">✓</span>
                <h2 id="inquiry-thanks" tabindex="-1">Thank you for reaching out.</h2>
                <p>We’ve received your inquiry and will be in touch soon.</p>
                <button class="button secondary" id="inquiry-again" type="button">Send another inquiry</button>
            </section>
        </form>
    </div></section>'''
def document(title, main, path, metadata=''):
    consent = f'''<section class="privacy-banner" aria-labelledby="privacy-banner-title" data-analytics-src="{esc(ANALYTICS_SCRIPT_PATH)}" hidden>
    <h2 id="privacy-banner-title">About your privacy</h2>
    <p>We use essential browser storage to remember your preferences. Optional analytics and visit journeys help us improve INGENrx. Choose what you'd like to allow. <a href="/privacy/">Privacy policy</a>.</p>
    <div class="privacy-actions" id="privacy-quick-choices">
        <button type="button" class="privacy-choice" id="privacy-configure" aria-controls="privacy-configuration" aria-expanded="false">Configure</button>
        <button type="button" class="privacy-choice" data-consent="declined">Only essential</button>
        <button type="button" class="privacy-choice" data-consent="accepted">Accept all</button>
    </div>
    <div id="privacy-configuration" hidden>
        <div class="privacy-category">
            <div><h3>Essential storage</h3><p>Remembers your privacy preferences.</p></div>
            <span class="privacy-essential-status">Always active</span>
        </div>
        <label class="privacy-category" for="privacy-analytics">
            <span><strong id="privacy-analytics-label">Website analytics</strong><span class="privacy-category-description" id="privacy-analytics-description">Aggregate traffic, device, location and referral information.</span></span>
            <input type="checkbox" id="privacy-analytics" aria-labelledby="privacy-analytics-label" aria-describedby="privacy-analytics-description">
        </label>
        <label class="privacy-category" for="privacy-journeys">
            <span><strong id="privacy-journeys-label">Visit journeys</strong><span class="privacy-category-description" id="privacy-journeys-description">Group pages visited, approximate location, device and estimated visit duration into anonymous sessions.</span></span>
            <input type="checkbox" id="privacy-journeys" aria-labelledby="privacy-journeys-label" aria-describedby="privacy-journeys-description">
        </label>
        <div class="privacy-configuration-actions">
            <button type="button" class="privacy-choice" id="privacy-back">Back</button>
            <button type="button" class="privacy-choice" id="privacy-save">Save preferences</button>
        </div>
    </div>
    <p class="privacy-choice-note">Change your preference anytime in the footer.</p>
</section>'''
    return f'''<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <meta name="theme-color" content="#101535">
    <title>{esc(title)}</title>{metadata}
    <link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;450;500;550;600;650;700&family=Manrope:wght@400;500;600;650;700;750;800&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="/assets/style.css">
    <link rel="stylesheet" href="/assets/opening.css">
    <script src="/assets/config.js" defer></script>
    <script src="/assets/site.js" defer></script>
</head>
<body>{nav(path)}<main id="main">{main}</main>{footer()}{consent}</body>
</html>'''

def canonical_url(path):
    return SITE_URL + path.rstrip('/') + '/'

def structured_data(page, description):
    path = page['path']
    url = canonical_url(path)
    home_url = canonical_url('/')
    org_id = home_url + '#organization'
    site_id = home_url + '#website'
    organization = {
        '@type': 'Organization', '@id': org_id, 'name': 'INGENrx Consulting',
        'legalName': 'INGENrx Consulting LLC', 'alternateName': 'INGENrx', 'url': home_url,
        'logo': SITE_URL + '/assets/logo.svg', 'email': 'contact@ingenrx.com',
        'description': by_path['/']['description'],
        'sameAs': ['https://www.linkedin.com/company/ingenrx/home/'],
    }
    website = {'@type': 'WebSite', '@id': site_id, 'name': 'INGENrx Consulting',
               'alternateName': 'INGENrx', 'url': home_url, 'publisher': {'@id': org_id}, 'inLanguage': 'en'}
    page_type = {'/about': 'AboutPage', '/contact': 'ContactPage', '/services': 'CollectionPage',
                 '/industries': 'CollectionPage', '/project-examples': 'CollectionPage',
                 '/insights': 'CollectionPage'}.get(path, 'WebPage')
    webpage = {'@type': page_type, '@id': url + '#webpage', 'url': url, 'name': page['title'],
               'description': description, 'isPartOf': {'@id': site_id}, 'publisher': {'@id': org_id},
               'inLanguage': 'en'}
    graph = [organization, website, webpage]
    if path != '/':
        segments = path.strip('/').split('/')
        ancestors = ['/' + '/'.join(segments[:i]) for i in range(1, len(segments))]
        trail = [('/', 'Home')] + [(ancestor, by_path[ancestor]['name']) for ancestor in ancestors]
        label = 'Contact' if path == '/contact' else page['name']
        trail.append((path, label))
        breadcrumb_id = url + '#breadcrumbs'
        graph.append({'@type': 'BreadcrumbList', '@id': breadcrumb_id, 'itemListElement': [
            {'@type': 'ListItem', 'position': i, 'name': name, 'item': canonical_url(route)}
            for i, (route, name) in enumerate(trail, 1)]})
        webpage['breadcrumb'] = {'@id': breadcrumb_id}
    if path.startswith('/services/'):
        service_id = url + '#service'
        graph.append({'@type': 'Service', '@id': service_id, 'url': url, 'name': page['name'],
                      'serviceType': page['name'], 'description': description, 'provider': {'@id': org_id}})
        webpage['mainEntity'] = {'@id': service_id}
    elif path.startswith('/project-examples/'):
        project_id = url + '#case-study'
        graph.append({'@type': 'CreativeWork', '@id': project_id, 'url': url, 'name': page['name'],
                      'description': description, 'genre': 'Case study', 'creator': {'@id': org_id},
                      'mainEntityOfPage': {'@id': webpage['@id']}})
        webpage['mainEntity'] = {'@id': project_id}
    elif path in ('/', '/about'):
        webpage['about'] = {'@id': org_id}
    data = json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False).replace('<', '\\u003c')
    return '\n    <script type="application/ld+json">' + data + '</script>'

def render(p):
    path=p['path']
    if path=='/': main=home()
    elif path=='/contact': main=contact(p)
    elif path=='/services': main=collection(p,services)
    elif path.startswith('/services/'): main=service_detail(p)
    elif path=='/industries': main=collection(p,industries)
    elif path=='/project-examples': main=projects_index(p)
    elif 'study' in p: main=case_detail(p)
    else: main=detail(p)
    description_text = p.get('description') or (intro(p)[1] or p['lines'][0])
    description = esc(description_text)
    url = esc(canonical_url(path))
    metadata = f'''
    <meta name="description" content="{description}">
    <meta property="og:title" content="{esc(p['title'])}">
    <meta property="og:description" content="{description}">
    <meta property="og:type" content="{'article' if 'study' in p else 'website'}">
    <meta property="og:site_name" content="INGENrx Consulting">
    <meta property="og:locale" content="en_US">
    <meta name="robots" content="index, follow, max-image-preview:large">
    <link rel="canonical" href="{url}">
    <meta property="og:url" content="{url}">
    <meta property="og:image" content="{esc(SITE_URL)}/assets/social-preview.jpg">
    <meta property="og:image:width" content="1200">
    <meta property="og:image:height" content="630">
    <meta property="og:image:alt" content="Colleagues discussing a workflow at a whiteboard">
    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:title" content="{esc(p['title'])}">
    <meta name="twitter:description" content="{description}">
    <meta name="twitter:image" content="{esc(SITE_URL)}/assets/social-preview.jpg">''' + structured_data(p, description_text)
    target = OUT / path.strip('/') / 'index.html'
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(document(p['title'], main, path, metadata))

published_pages = pages + case_studies
for page in published_pages:
    render(page)

not_found = f'''<section class="page-intro"><div class="container">
    <h1>Page not found</h1>
    <p>Use the main menu or choose one of these links to find what you need.</p>
    <div class="actions">{a('Return home', '/', 'button white')}{a('Explore services', '/services/', 'text-link')}</div>
</div></section>'''
(OUT / '404.html').write_text(document('Page not found | INGENrx', not_found, '/404', '\n    <meta name="robots" content="noindex">'))

sitemap_pages = ''.join(f'  <url><loc>{esc(canonical_url(page["path"]))}</loc></url>\n' for page in published_pages)
(OUT / 'sitemap.xml').write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n'
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + sitemap_pages + '</urlset>\n'
)
(OUT / 'robots.txt').write_text(f'User-agent: *\nAllow: /\nDisallow: /api/\n\nUser-agent: OAI-SearchBot\nAllow: /\nDisallow: /api/\n\nSitemap: {SITE_URL}/sitemap.xml\n')

print(f'Built {len(published_pages)} pages.')
