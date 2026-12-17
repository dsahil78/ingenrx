from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit
import json
import xml.etree.ElementTree as ET

root = Path(__file__).parent / 'dist'
errors = []
expected_routes = [line.split('  •')[0].strip() for line in
                   (root.parent / 'content/website-copy.txt').read_text().splitlines()
                   if line.startswith('/')]
expected_routes += ['/project-examples/' + study['slug'] for study in
                    json.loads((root.parent / 'content/case-studies.json').read_text())]
for route in expected_routes:
    if not (root / route.strip('/') / 'index.html').is_file():
        errors.append(f'Missing generated page: {route}')
if not (root / '404.html').is_file():
    errors.append('Missing custom 404 page')
class Check(HTMLParser):
    def __init__(self, source):
        super().__init__(); self.source = source; self.h1 = 0; self.ids = set(); self.fragments = []
        self.title = ''; self.description = ''; self.canonical = ''; self.schema = ''; self.capture = None
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'title': self.capture = 'title'
        if tag == 'script' and attrs.get('type') == 'application/ld+json': self.capture = 'schema'
        if tag == 'meta' and attrs.get('name') == 'description': self.description = attrs.get('content', '')
        if tag == 'link' and attrs.get('rel') == 'canonical': self.canonical = attrs.get('href', '')
        if tag == 'h1': self.h1 += 1
        if 'id' in attrs:
            if attrs['id'] in self.ids: errors.append(f'{self.source}: duplicate ID {attrs["id"]}')
            self.ids.add(attrs['id'])
        if tag == 'img' and 'alt' not in attrs: errors.append(f'{self.source}: image missing alt')
        for key in ('href', 'src'):
            value = attrs.get(key, '')
            if value.startswith('#'):
                self.fragments.append((root / self.source, unquote(value[1:]), value))
            if not value.startswith('/') or value.startswith('//'): continue
            url = urlsplit(value)
            path = root / unquote(url.path).lstrip('/')
            if path.is_dir(): path /= 'index.html'
            if not path.is_file(): errors.append(f'{self.source}: missing {value}')
            elif url.fragment and path.suffix == '.html':
                self.fragments.append((path, unquote(url.fragment), value))
    def handle_data(self, data):
        if self.capture:
            setattr(self, self.capture, getattr(self, self.capture) + data)
    def handle_endtag(self, tag):
        if tag == 'title' or tag == 'script': self.capture = None
documents = {}
for file in root.rglob('*.html'):
    parser = Check(file.relative_to(root)); parser.feed(file.read_text())
    documents[file] = parser
    if parser.h1 != 1: errors.append(f'{file}: expected one H1, found {parser.h1}')
for file, parser in documents.items():
    for target, fragment, value in parser.fragments:
        if fragment not in documents[target].ids: errors.append(f'{file}: missing fragment {value}')

sitemap = ET.parse(root / 'sitemap.xml')
sitemap_urls = [loc.text for loc in sitemap.findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
published = [parser for file, parser in documents.items() if file.name == 'index.html']
for field in ('title', 'description', 'canonical'):
    values = [getattr(parser, field) for parser in published]
    if not all(values) or len(values) != len(set(values)): errors.append(f'Missing or duplicate page {field}.')
if set(sitemap_urls) != {parser.canonical for parser in published} or len(sitemap_urls) != len(published):
    errors.append('Sitemap does not match canonical page URLs.')
for parser in published:
    expected_path = '/' + str(parser.source.parent).replace('.', '').strip('/')
    if urlsplit(parser.canonical).path.rstrip('/') != expected_path.rstrip('/'):
        errors.append(f'{parser.source}: incorrect canonical route.')
    try:
        graph = json.loads(parser.schema)['@graph']
        if not any(node.get('@type') == 'Organization' for node in graph) or not any(node.get('@id') == parser.canonical + '#webpage' for node in graph):
            errors.append(f'{parser.source}: missing page or organization structured data.')
    except (ValueError, KeyError, TypeError):
        errors.append(f'{parser.source}: invalid structured data.')
if errors: raise SystemExit('\n'.join(errors))
print(f'Checked {len(list(root.rglob("*.html")))} HTML files: internal links, assets, anchors, image alt text, headings, metadata, canonicals, sitemap and structured data passed.')
