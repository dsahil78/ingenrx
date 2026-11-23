"""Opening page composition, inspired by the supplied Dribbble reference."""

def hero_photos():
    return (
        '<img class="hero-photograph is-current" data-hero-photo="business" src="/assets/hero-process.webp" alt="" fetchpriority="high">'
        '<img class="hero-photograph" data-hero-photo="digital" src="/assets/hero-digital.webp" alt="" fetchpriority="low" decoding="async">'
        '<img class="hero-photograph" data-hero-photo="ai" src="/assets/hero-ai.webp" alt="" fetchpriority="low" decoding="async">'
    )

def home_opening(a, icon, pages):
    groups = [
        ('process', 'Improve how work gets done', 'Find where work slows down or waste occurs. Simplify handoffs, improve the systems your teams use, and keep delivery on track.', [
            ('Process mapping', '/services/process-mapping', 'See the steps, owners, and systems behind your workflows.'),
            ('Process improvement', '/services/process-improvement', 'Reduce delays, rework, and duplicated effort.'),
            ('Infrastructure optimization', '/services/infrastructure-optimization', 'Improve the cost and reliability of your technology.'),
            ('ESG reporting', '/services/esg-reporting', 'Make reporting data easier to collect and trace.'),
            ('Program & project management', '/services/program-project-management', 'Keep teams aligned on priorities, milestones, and decisions.')]),
        ('digital', 'Build or grow a digital product', 'Launch a website, mobile app, or online store. Improve an existing product or help more customers find and use it.', [
            ('Web development', '/services/digital-transformation/web-development', 'Make your customers’ next step easier.'),
            ('Mobile app development', '/services/digital-transformation/mobile-app-development', 'Build around what people need on the go.'),
            ('Product management', '/services/digital-transformation/product-management-development', 'Turn ideas and priorities into useful releases.'),
            ('Digital marketing & SEO', '/services/digital-transformation/digital-marketing-seo', 'Help the right customers find you.'),
            ('eCommerce', '/services/digital-transformation/ecommerce', 'Connect discovery, checkout, and fulfillment.')]),
        ('ai', 'Put AI to work', 'Pick a workflow where AI can help. Test it with your team, define when people need to step in, and measure results.', [
            ('AI enablement & adoption', '/services/ai-enablement-adoption', 'Select practical use cases, test AI agents, and roll out with clear human oversight.')])
    ]
    panels = ''
    for index, (kind, title, description, links) in enumerate(groups):
        cards = ''.join(f'<a href="{path}/"><h4>{label}</h4><p>{text}</p><span class="capability-link">Explore service</span></a>' for label, path, text in links)
        panels += f'<details class="capability" name="capabilities" {"open" if index == 0 else ""}><summary><span class="capability-title"><span class="capability-icon">{icon(kind)}</span>{title}</span><span class="expand-icon" aria-hidden="true"></span></summary><div class="capability-body"><p>{description}</p><div class="capability-links">{cards}</div></div></details>'
    return '''<section class="immersive-hero" aria-label="How INGENrx can help">''' + hero_photos() + '''<div class="hero-shade"></div><div class="container immersive-content" id="hero-panel" role="tabpanel" aria-labelledby="hero-tab-business"><div class="hero-message"><h1 id="hero-title">Improve how<br>your business<br><em>works.</em></h1><p id="hero-description">Simplify processes. Build digital products. Put AI to work.<br> We turn your next challenge into a practical way forward.</p><div class="actions">'''+a('Book a discovery call', '/contact/', 'button hero-primary')+'''<a class="hero-secondary" id="hero-service-link" href="/services/">Explore our services</a></div></div></div><div class="hero-switcher"><div class="container hero-tabs" role="tablist" aria-label="Explore our expertise"><button class="hero-tab" id="hero-tab-business" type="button" role="tab" aria-selected="true" aria-controls="hero-panel" tabindex="0" data-slide="business"><span>'''+icon('process')+'''</span><span>Better ways of working<small>Process & business transformation</small></span></button><button class="hero-tab" id="hero-tab-digital" type="button" role="tab" aria-selected="false" aria-controls="hero-panel" tabindex="-1" data-slide="digital"><span>'''+icon('digital')+'''</span><span>Digital that makes a difference<small>Products, platforms & experiences</small></span></button><button class="hero-tab" id="hero-tab-ai" type="button" role="tab" aria-selected="false" aria-controls="hero-panel" tabindex="-1" data-slide="ai"><span>'''+icon('ai')+'''</span><span>AI with a clear purpose<small>Practical pilots & responsible adoption</small></span></button></div></div></section>
    <section class="intro-editorial"><div class="container"><div class="editorial-grid"><div class="editorial-copy"><h2>Business change.<br>Built around people.<br><span>Designed for progress.</span></h2><p>Technology is only part of the picture. We bring business teams and technology teams together to improve how your organization works.</p><p>From the first assessment through rollout, we work alongside your team with clear goals and a plan to measure progress.</p>'''+a('Get to know INGENrx', '/about/', 'button editorial-button')+'''</div><div class="editorial-visual"><img src="/assets/workspace.jpg" alt="A bright, open workplace with spaces for collaboration" width="1600" height="1067" loading="lazy"><div class="editorial-caption"><span>GLOBAL PERSPECTIVE.<br>HANDS-ON SUPPORT.</span><span class="caption-emblem" aria-hidden="true">'''+icon('globe')+'''</span></div><div class="editorial-pattern" aria-hidden="true"></div></div></div><div class="company-facts"><div><span>FOUNDED</span><strong>2019</strong></div><div><span>OUR PRESENCE</span><strong>United States · Canada · India</strong></div><div><span>WHO WE SUPPORT</span><strong>Startups to enterprises</strong></div></div></div></section>
    <section class="capabilities-section" id="possibilities"><div class="container"><div class="capabilities-heading"><h2>What do you want<br>to change?</h2><p>Start with the outcome. We’ll help you find the right path.</p></div><div class="capabilities-list">'''+panels+'''</div><div class="capabilities-footer"><span>One workflow can call for several services.</span>'''+a('Explore all services', '/services/', 'text-link')+'''</div></div></section>'''
