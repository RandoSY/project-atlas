"""Check all static HTML references after generated downloads exist."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote, urljoin
import sys
root = Path(sys.argv[1]).resolve()
public = 'https://randosy.github.io/project-atlas/'
class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.refs = []
    def handle_starttag(self, tag, attrs):
        self.refs.extend(v for k,v in attrs if k in ('href','src','poster') and v)
missing = set()
checked = 0
for page in sorted((root/'atlas').rglob('*.html')):
    parser = Links()
    parser.feed(page.read_text(encoding='utf-8'))
    page_url = public + page.relative_to(root).as_posix()
    for ref in parser.refs:
        raw = urlsplit(ref)
        if raw.scheme or raw.netloc:
            if not ref.startswith(public):
                continue
        if not raw.path:
            continue
        url = urlsplit(urljoin(page_url, ref))
        if url.netloc != 'randosy.github.io' or not url.path.startswith('/project-atlas/'):
            missing.add((str(page.relative_to(root)), ref))
            continue
        target = root / unquote(url.path.removeprefix('/project-atlas/'))
        if target.is_dir():
            target = target / 'index.html'
        checked += 1
        if not target.is_file() or target.stat().st_size == 0:
            missing.add((str(page.relative_to(root)), ref))
for page, ref in sorted(missing):
    print(f'::error::{page}: unresolved local reference {ref}')
print(f'Final local link audit: {checked} references, {len(missing)} unresolved')
if missing:
    sys.exit(1)


# Atlas 3.0: one canonical exhibit directory, with no duplicate primary targets.
import re
from collections import Counter
directory = (root / 'atlas/exhibits/index.html').read_text(encoding='utf-8')
cards = re.findall(r'<article class="atlas-exhibit[^>]*>[\s\S]*?</article>', directory)
targets = []
for card in cards:
    match = re.search(r'<h3><a href="([^"]+)"', card)
    assert match, 'Exhibit card lacks a primary heading link'
    targets.append(match.group(1))
assert len(targets) >= 26 and len(set(targets)) == len(targets), 'Missing or duplicate exhibits'
assert all(f'id="{key}"' in directory for key in ('science','computing','engineering','human','research')), 'Missing gallery'
home = (root / 'atlas/index.html').read_text(encoding='utf-8')
tabs = re.findall(r'data-tab="([^"]+)"', home)
panels = re.findall(r'data-panel="([^"]+)"', home)
assert tabs == panels and 'computing' in tabs, 'Homepage tab/panel mismatch'
assert 'href="exhibits/"' in home and 'Learning pathways' not in home, 'Canonical gallery navigation missing'
assert 'id="quick-start"' in home and 'href="handbook/"' in home and 'handbook/v2.0.10.html' in home
assert 'from-idea-to-publication/' in home
assert 'v2.10' in (root / 'atlas/handbook/index.html').read_text(encoding='utf-8')
assert 'v2.0.10' in (root / 'atlas/handbook/v2.0.10.html').read_text(encoding='utf-8')
print(f'Atlas navigation audit: {len(targets)} unique exhibits, five galleries and {len(tabs)} homepage tabs')
