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
