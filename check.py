from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit
import json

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
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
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
documents = {}
for file in root.rglob('*.html'):
    parser = Check(file.relative_to(root)); parser.feed(file.read_text())
    documents[file] = parser
    if parser.h1 != 1: errors.append(f'{file}: expected one H1, found {parser.h1}')
for file, parser in documents.items():
    for target, fragment, value in parser.fragments:
        if fragment not in documents[target].ids: errors.append(f'{file}: missing fragment {value}')
if errors: raise SystemExit('\n'.join(errors))
print(f'Checked {len(list(root.rglob("*.html")))} HTML files: internal links, assets, anchors, image alt text, and page headings passed.')
