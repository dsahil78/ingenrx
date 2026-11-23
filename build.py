from pathlib import Path
import re, html, json, math

ROOT = Path(__file__).parent
OUT = ROOT / 'dist'
esc = html.escape
lines = (ROOT / 'content/website-copy.txt').read_text().splitlines()
pages = []
for i, line in enumerate(lines):
    if line.startswith('/'):
        route = line.split('  •')[0].strip()
        title = line.split('SEO title: ')[-1] if 'SEO title: ' in line else lines[i-1] + ' | INGENrx'
        end = next((j-1 for j in range(i+1, len(lines)) if lines[j].startswith('/')), len(lines))
        body = lines[i+1:end]
        if 'Shared footer' in body: body = body[:body.index('Shared footer')]
        pages.append(dict(path=route, name=lines[i-1], title=title, lines=body))
by_path = {p['path']: p for p in pages}
services = [p for p in pages if p['path'].startswith('/services/') and p['path'].count('/') == 2]
industries = [p for p in pages if p['path'].startswith('/industries/') and 'business-functions' not in p['path']]
projects = [p for p in pages if p['path'].startswith('/project-examples/')]
icons = {
 'digital': '<rect x="4" y="5" width="24" height="18" rx="2"/><path d="M4 11h24M11 28h10M16 23v5"/>',
 'process': '<rect x="3" y="4" width="9" height="9" rx="2"/><rect x="20" y="20" width="9" height="9" rx="2"/><path d="M12 8h7a5 5 0 0 1 5 5v7M8 13v11h12"/>',
 'ai': '<path d="M16 3v5m0 16v5M3 16h5m16 0h5M7 7l4 4m10 10 4 4M7 25l4-4M21 11l4-4"/><rect x="9" y="9" width="14" height="14" rx="5"/><circle cx="16" cy="16" r="2"/>',
 'globe': '<circle cx="16" cy="16" r="13"/><ellipse cx="16" cy="16" rx="6" ry="13"/><path d="M3 16h26M5 9h22M5 23h22"/>'
}
def icon(kind='digital'): return '<svg viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.4" aria-hidden="true">'+icons[kind]+'</svg>'
def a(label, path, cls='button'): return f'<a class="{cls}" href="{path}">{esc(label)}</a>'
def button_path(label):
    key=label.lower().removeprefix('explore ')
    if 'discovery' in key: return '/contact/'
    if 'support for your team' in key: return '/industries/business-functions/'
    for p in pages:
        if p['name'].lower()==key or (key=='ai enablement' and 'ai-enablement' in p['path']): return p['path'].rstrip('/')+'/'
    return '/services/'
def buttons(line): return '<div class="actions">'+''.join(a(b.strip(),button_path(b.strip()),'button' if j==0 else 'button secondary') for j,b in enumerate(line.removeprefix('Buttons  ').split('  •  ')))+'</div>'
def nav(path):
    items=[('About','/about/'),('Services','/services/'),('Industries','/industries/'),('Project Examples','/project-examples/'),('Insights','/insights/')]
    return '''<a class="skip" href="#main">Skip to content</a><header class="site-header"><div class="container nav-wrap"><a class="brand" href="/" aria-label="INGENrx home"><img src="/assets/logo.svg" alt="INGENrx Consulting" width="50" height="60"><span>INGEN<span class="rx">rx</span><small>CONSULTING</small></span></a><button class="menu-toggle" aria-expanded="false" aria-controls="primary-nav" aria-label="Open navigation"><span></span><span></span></button><nav id="primary-nav" aria-label="Main navigation">'''+''.join(f'<a href="{url}"'+(' aria-current="page"' if path.rstrip('/')==url.rstrip('/') else '')+f'>{label}</a>' for label,url in items)+a("Let’s talk",'/contact/','button nav-cta')+'</nav></div></header>'
def footer(): return '''<footer><div class="container"><div class="footer-top"><a class="footer-brand" href="/">INGEN<span>rx</span><small>CONSULTING</small></a><p>Improve processes. Build digital products.<br>Put AI to work.</p><a class="text-link" href="/contact/">Start a conversation</a></div><div class="footer-bottom"><span>© 2026 INGENrx Consulting</span><div><a href="/about/">About</a><a href="/services/">Services</a><a href="/industries/">Industries</a><a href="/project-examples/">Project Examples</a><a href="/insights/">Insights</a><a href="/contact/">Contact</a></div><span>United States · Canada · India</span></div></div></footer>'''
def cta(): return '''<section class="closing"><div class="container closing-inner"><div><span class="eyebrow">LET’S MOVE FORWARD</span><h2>Where should<br>we start<span>?</span></h2></div><div><p>Tell us what you want to improve or build. We’ll discuss the outcome, what’s getting in the way, and where it makes sense to start.</p>'''+a('Book a discovery call','/contact/','button white')+'</div></div></section>'
def art():
    return '''<div class="hero-art" aria-hidden="true"><div class="orbit orbit-one"></div><div class="orbit orbit-two"></div><div class="art-grid"><div class="tile tile-quarter"><i></i></div><div class="tile tile-globe">'''+icon('globe')+'''</div><div class="tile tile-lines"><i></i><i></i><i></i><i></i><i></i></div><div class="tile tile-ring"><i></i></div><div class="tile tile-small"><i></i></div><div class="tile tile-checker"></div></div><div class="art-caption">CLARITY. MOMENTUM. PROGRESS.</div><span class="art-star">✳</span></div>'''
def project_cards():
    labels=['DIGITAL TRANSFORMATION','PROCESS IMPROVEMENT','AI ENABLEMENT']
    graphics=['<div class="mock-shop"><div class="mock-browser"><i></i><i></i><i></i></div><div class="shop-content"><div class="product-shape"></div><div class="shop-lines"><span></span><span></span><span></span><b>Checkout</b></div></div></div>','<div class="workflow"><div>Agreement</div><i></i><div>Clear handoff</div><i></i><div class="selected">Ready for kickoff</div></div>','<div class="ai-demo"><span>'+icon('ai')+'</span><div class="ai-request">Incoming request<span>Review · Classify · Route</span></div><div class="review-tag">✓ Human review</div></div>']
    return '<div class="project-grid">'+''.join(f'<a class="project-card" href="{p["path"]}/"><div class="project-visual pv-{i}">{graphics[i]}</div><div class="project-info"><span class="eyebrow">{labels[i]}</span><h3>{esc(p["name"])}</h3><span class="text-link">Explore the approach</span></div></a>' for i,p in enumerate(projects))+'</div>'
def home():
    return '''<section class="hero"><div class="container hero-layout"><div class="hero-copy"><span class="eyebrow light">BUSINESS CHANGE. MADE PRACTICAL.</span><h1>Improve how<br>your business<br><span>works.</span></h1><p>We help teams simplify processes, build digital products, and put AI to work. From the first assessment through rollout.</p><div class="actions">'''+a('Book a discovery call','/contact/','button orange')+a('Explore services','/services/','button ghost')+'''</div></div>'''+art()+'''</div><div class="container hero-bottom"><span>Clear goals. Hands-on delivery. Measurable progress.</span><a href="#possibilities">Explore what’s possible <span class="scroll-line"></span></a></div></section><section class="presence"><div class="container presence-inner"><p>A boutique consulting partner.<br><strong>A global perspective.</strong></p><div><span>ESTABLISHED</span><strong>2019</strong></div><div><span>OUR PRESENCE</span><strong>United States <i>·</i> Canada <i>·</i> India</strong></div><div><span>TEAMS WE SUPPORT</span><strong>Startups to enterprises</strong></div></div></section><section class="section" id="possibilities"><div class="container"><div class="section-heading"><div><span class="eyebrow">START WITH THE OUTCOME</span><h2>What do you<br>want to change<span class="purple">?</span></h2></div><p>Big change starts with a clear next step.<br>Let’s find yours.</p></div><div class="outcome-grid">'''+''.join('<a class="outcome-card" href="'+url+'"><span class="line-icon">'+icon(ic)+'</span><h3>'+title+'</h3><p>'+body+'</p><span class="text-link">'+label+'</span></a>' for ic,title,body,label,url in [
    ('process','Improve how<br>work gets done','Find where work slows down or waste occurs. Simplify handoffs, improve your systems, and keep delivery on track.','Explore process improvement','/services/process-improvement/'),
    ('digital','Build or grow a<br>digital product','Launch a website, mobile app, or online store. Improve an existing product or help more customers find and use it.','Explore digital transformation','/services/digital-transformation/'),
    ('ai','Put AI<br>to work','Pick a workflow where AI can help. Test it with your team, define human oversight, and measure the results.','Explore AI enablement','/services/ai-enablement-adoption/')])+'''</div></div></section><section class="section services-section"><div class="container services-layout"><div class="service-intro"><span class="eyebrow light">OUR EXPERTISE</span><h2>The right support.<br>At every step.</h2><p>From a single workflow to a change that spans teams, we bring business and technology together.</p>'''+a('All services','/services/','button ghost')+'''<div class="mini-motif" aria-hidden="true"><span></span><span></span><span></span><span></span></div></div><div class="service-list">'''+''.join(f'<a href="{p["path"]}/"><span>{esc(p["name"])}</span><b aria-hidden="true">+</b></a>' for p in services)+'''</div></div></section><section class="section"><div class="container"><div class="section-heading"><div><span class="eyebrow">FROM IDEAS TO ACTION</span><h2>See what change<br>can look like.</h2></div><div><p>Three common challenges. A practical approach.<br>Clear measures of progress.</p>'''+a('All project examples','/project-examples/','text-link')+'''</div></div><p class="illustrative-label">Illustrative project examples</p>'''+project_cards()+'''</div></section><section class="industry-section"><div class="industry-photo"><img src="/assets/workspace.jpg" width="1600" height="1067" alt="Open, sunlit workplace with collaborative meeting spaces" loading="lazy"><span>Different industries.<br>Shared ambition.</span></div><div class="industry-copy"><span class="eyebrow">BUILT AROUND YOUR WORLD</span><h2>Your industry.<br>Your challenges.<br>Our starting point.</h2><p>Every organization works differently. We start with your workflows, customers, and obligations so the plan fits your business.</p><div class="industry-links">'''+''.join(a(p['name'],p['path']+'/','') for p in industries)+'''</div>'''+a('Explore industries','/industries/','text-link')+'''</div></section><section class="section approach"><div class="container"><div class="section-heading"><div><span class="eyebrow">HOW WE WORK</span><h2>With your team.<br>From start to progress.</h2></div>'''+a('Get to know INGENrx','/about/','text-link')+'''</div><div class="steps">'''+''.join(f'<div><span class="step-mark" aria-hidden="true"></span><h3>{title}</h3><p>{body}</p></div>' for title,body in [('Define the outcome','Agree on the problem, who it affects, and how you will know the work has helped.'),('Understand today','Review your workflows, tools, and data. Find what can change quickly and what needs more work.'),('Deliver in steps','Set priorities, agree on owners, and test changes with the people who will use them.'),('Make change last','Review results, track adoption, and hand over with clear ownership.')])+'''</div></div></section>'''+cta()
def intro(p):
    ls=p['lines']; heading=ls[0]; desc=ls[1] if len(ls)>1 and not ls[1].startswith('Buttons') and '  ' not in ls[1] else ''
    if p['path'].startswith('/project-examples/'):
        heading=p['name']; desc=ls[0]
    return '<section class="page-intro"><div class="container"><div class="breadcrumbs"><a href="/">Home</a><span>/</span>'+esc(p['name'].replace('Contact and Shared Copy','Contact'))+'</div><span class="eyebrow light">'+esc(p['name'].replace('Contact and Shared Copy','LET’S TALK'))+'</span><h1>'+esc(heading)+'</h1>'+('<p>'+esc(desc)+'</p>' if desc else '')+'</div><div class="intro-shape" aria-hidden="true"></div></section>', desc
def collection(p, items):
    head,_=intro(p)
    cards=''
    for i,item in enumerate(items):
        detail=next((l.split('  ',1)[1] for l in p['lines'] if '  ' in l and l.split('  ',1)[0].lower()==item['name'].lower()),item['lines'][0])
        cards+=f'<a class="directory-card" href="{item["path"]}/"><span class="line-icon">{icon(["digital","process","ai","globe"][i%4])}</span><h2>{esc(item["name"])}</h2><p>{esc(detail)}</p><span class="text-link">Explore {esc(item["name"].lower())}</span></a>'
    more=''
    if p['path']=='/industries': more='<div class="callout"><h2>Start with your team.</h2><p>Find support for Marketing, Sales, HR, Procurement, Compliance, IT, and Operations.</p>'+a('Support by business function','/industries/business-functions/')+'</div>'
    if p['path']=='/services': more='<div class="callout"><h2>One workflow can call for several services.</h2><p>'+esc(p['lines'][-2])+'</p>'+a('Let’s discuss your workflow','/contact/')+'</div>'
    return head+'<section class="section"><div class="container"><div class="directory-grid">'+cards+'</div>'+more+'</div></section>'+cta()
def detail(p):
    head,desc=intro(p); body=[]; cards=[]
    def flush():
        if cards: body.append('<div class="detail-cards">'+''.join(cards)+'</div>'); cards.clear()
    start=1 if p['path'].startswith('/project-examples/') else (2 if desc else 1)
    for line in p['lines'][start:]:
        if line.startswith('Buttons'): flush(); body.append(buttons(line))
        elif '  ' in line:
            label,text=line.split('  ',1)
            target=next((x['path']+'/' for x in pages if x['name'].lower()==label.lower()),None)
            cards.append('<div class="detail-card"><h3>'+esc(label)+'</h3><p>'+esc(text)+'</p>'+(a('Explore '+label.lower(),target,'text-link') if target else '')+'</div>')
        elif len(line)<65 and not line.endswith('.'):
            flush(); body.append('<h2>'+esc(line)+'</h2>')
        else: flush(); body.append('<p>'+esc(line)+'</p>')
    flush()
    extra='<div class="team-tags">'+''.join('<span>'+x+'</span>' for x in ['Marketing','Sales','HR','Procurement','Compliance','IT','Operations'])+'</div>' if p['path']=='/about' else ''
    return head+'<section class="section"><div class="container article-layout"><aside><span class="eyebrow">LET’S MAKE PROGRESS</span><p>A clear outcome.<br>A practical plan.<br>Your team, involved.</p>'+a('Talk about your project','/contact/','text-link')+'</aside><article>'+''.join(body)+extra+'</article></div></section>'+cta()
def contact(p):
    head,_=intro(p)
    return head+'''<section class="section"><div class="container contact-layout"><div><span class="eyebrow">A GOOD PLACE TO START</span><h2>Your next change<br>starts here.</h2><p>Bring a specific project or a problem you’re still defining. On the discovery call, we’ll discuss your goals, what’s getting in the way, and whether INGENrx can help.</p><div class="contact-detail"><span>OUR PRESENCE</span><p>United States · Canada · India</p></div><div class="contact-detail"><span>WHAT WE’LL DISCUSS</span><p>Your goals, your current challenges,<br>and a sensible next step.</p></div><a id="booking-link" class="button" hidden>Book a discovery call</a></div><form id="contact-form"><h2>Tell us about your project</h2><div class="form-row"><label>Name<input name="name" autocomplete="name" required placeholder="Your full name"></label><label>Work email<input name="email" type="email" autocomplete="email" required placeholder="you@company.com"></label></div><label>Organization<input name="organization" autocomplete="organization" required placeholder="Company or organization"></label><label>What would you like help with?<textarea name="message" rows="5" required placeholder="Tell us what you want to improve or build."></textarea></label><p class="form-note" id="form-note">Direct messaging will be available soon. For now, prepare and save your inquiry.</p><button class="button" id="submit-inquiry" type="submit">Prepare inquiry</button><div id="form-result" role="status" hidden><h3>Your inquiry is ready</h3><p id="result-note">Save this draft to send when contact details are available. It has not been sent.</p><pre id="inquiry-preview"></pre><div class="actions"><button class="button" type="button" id="download-inquiry">Download inquiry</button><button class="button secondary" type="button" id="copy-inquiry">Copy text</button></div></div></form></div></section>'''
def render(p):
    path=p['path']
    if path=='/': main=home()
    elif path=='/contact': main=contact(p)
    elif path=='/services': main=collection(p,services)
    elif path=='/industries': main=collection(p,industries)
    elif path=='/project-examples': main=intro(p)[0]+'<section class="section"><div class="container"><p class="illustrative-label">Illustrative examples · Approaches and measures, not client results</p>'+project_cards()+'</div></section>'+cta()
    else: main=detail(p)
    description=next((l for l in p['lines'][1:] if len(l)>80 and '  ' not in l),p['lines'][0])
    content='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="theme-color" content="#101535"><title>'''+esc(p['title'])+'''</title><meta name="description" content="'''+esc(description,quote=True)+'''"><meta property="og:title" content="'''+esc(p['title'],quote=True)+'''"><meta property="og:description" content="'''+esc(description,quote=True)+'''"><meta property="og:type" content="website"><link rel="icon" href="/assets/favicon.svg" type="image/svg+xml"><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;450;500;550;600;650;700&family=Manrope:wght@400;500;600;650;700;750;800&display=swap" rel="stylesheet"><link rel="stylesheet" href="/assets/style.css"><script src="/assets/config.js" defer></script><script src="/assets/site.js" defer></script></head><body>'''+nav(path)+'<main id="main">'+main+'</main>'+footer()+'</body></html>'
    target=OUT/path.strip('/')/'index.html'; target.parent.mkdir(parents=True,exist_ok=True); target.write_text(content)
for p in pages: render(p)
(OUT/'404.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Page not found | INGENrx</title><link rel="stylesheet" href="/assets/style.css"><main class="container section"><h1>Let’s get you back on track.</h1><p>We couldn’t find this page.</p><a class="button" href="/">Return home</a></main></html>')
print(f'Built {len(pages)} pages.')
