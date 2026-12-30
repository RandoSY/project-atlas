"""Check all static HTML references after generated downloads exist."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote, urljoin
import sys
root = Path(sys.argv[1]).resolve()
public = 'https://randosy.github.io/project-atlas/'

# Install a single, complete static site menu in every staged HTML page.
# This runs after the PDF editions have been rendered, preserving print pagination.
# All links remain available without JavaScript; the mobile disclosure is progressively enhanced.
import html
import posixpath
import re

MENU = [
    ('Home', ''), ('Start here', 'start-here/'),
    ('Exhibits', 'exhibits/'), ('Ideas', 'ideas/'),
    ('Projects', 'inventory/'), ('Repositories', 'repositories/'),
    ('Handbook', 'handbook/'), ('AI: Full Disclosure', 'purpose/'),
    ('About', '#about'), ('Future', '#future'),
]
# Subject navigation belongs to the single Exhibits directory, not every page.
GALLERIES = []
NAV_STYLE = """
<style id="atlas-global-nav-style">
#atlas-global-nav{box-sizing:border-box;display:block;flex:0 0 auto;min-width:0;width:100%;max-width:none;margin:0 0 .65rem;padding:.35rem clamp(.5rem,2vw,1.15rem);background:#f4f6ef;color:#173d45;border-bottom:1px solid #b9cac1;font:600 13px/1.35 system-ui,Arial,sans-serif;text-align:left;position:relative;z-index:2}
#atlas-global-nav .atlas-global-inner{max-width:1440px;margin:0 auto;display:flex;align-items:center;flex-wrap:wrap;gap:.2rem .75rem}
#atlas-global-nav .atlas-global-links,#atlas-global-nav .atlas-global-galleries{display:flex;align-items:center;flex-wrap:wrap;gap:.1rem .3rem;min-width:0}
#atlas-global-nav a{box-sizing:border-box;display:inline-flex;align-items:center;justify-content:center;min-height:30px;margin:0;padding:.24rem .45rem;color:#173d45!important;background:transparent;border:1px solid transparent;border-radius:4px;text-decoration:none!important;font:600 12.5px/1.25 system-ui,Arial,sans-serif;white-space:nowrap;letter-spacing:normal;max-width:100%}
#atlas-global-nav a:hover,#atlas-global-nav a:focus-visible{background:#e1ebe2;border-color:#9fb8aa;outline:2px solid #17685f;outline-offset:1px}
#atlas-global-nav a[aria-current=page]{background:#dcebe0;border-color:#b2cdbd}
#atlas-global-nav a.atlas-global-home{color:#173d45!important;font-weight:800;padding:.32rem .6rem;letter-spacing:.025em;gap:.4rem}
#atlas-global-nav .atlas-global-home img{display:block;width:26px;height:26px;max-width:none;flex:none;object-fit:contain;border-radius:50%}
#atlas-global-nav .atlas-global-toggle{display:none;appearance:none;border:1px solid #9fb8aa;border-radius:4px;background:#fff;color:#173d45;font:inherit;padding:.4rem .75rem;min-height:40px;cursor:pointer}
#atlas-global-nav .atlas-global-toggle:focus-visible{outline:2px solid #17685f;outline-offset:2px}
@media(min-width:641px){#atlas-global-nav{width:min(calc(100vw - 32px),1440px);margin-inline:calc((100% - min(calc(100vw - 32px),1440px))/2)}#atlas-global-nav .atlas-global-inner{gap:.15rem .35rem}#atlas-global-nav .atlas-global-links{gap:.1rem .18rem}#atlas-global-nav a{padding:.24rem .36rem}}
@media(max-width:640px){#atlas-global-nav .atlas-global-inner{justify-content:space-between}#atlas-global-nav .atlas-global-links{flex:1 1 100%;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.2rem}#atlas-global-nav .atlas-global-links a{justify-content:flex-start;white-space:normal;min-height:44px}#atlas-global-nav.atlas-menu-ready .atlas-global-toggle{display:inline-flex;align-items:center}#atlas-global-nav.atlas-menu-ready .atlas-global-links[hidden]{display:none!important}}
#atlas-global-nav .atlas-global-galleries{flex:1 1 100%;border-top:1px solid #d6e0d9;padding-top:.15rem}
#atlas-global-nav .atlas-global-galleries a{font-size:11.5px;min-height:25px}
#atlas-global-nav .atlas-global-label{font-size:10px;letter-spacing:.07em;text-transform:uppercase;color:#586f63;padding:0 .45rem}
@media(max-width:640px){#atlas-global-nav{padding:.35rem .4rem}#atlas-global-nav .atlas-global-inner{gap:.1rem .25rem}#atlas-global-nav a{min-height:34px;padding:.25rem .4rem}#atlas-global-nav .atlas-global-galleries a{min-height:30px}}
@media print{#atlas-global-nav{display:none!important}}
</style>
"""

class NavigationMarkup(HTMLParser):
    """Locate real HTML tags without rewriting document text or embedded code."""
    def __init__(self, source):
        super().__init__(convert_charrefs=False)
        self.source = source
        self.offsets = [0]
        for line in source.splitlines(keepends=True):
            self.offsets.append(self.offsets[-1] + len(line))
        self.body_end = None
        self.head_close = None
        self.global_headers = []
        self.header_stack = []
        self.first_heading = None
        self.nav_stack = []
        self.navs = []
        self.global_links = []
        self.images = []
        self.global_count = 0
        self.feed(source)

    def source_position(self):
        line, col = self.getpos()
        return self.offsets[line-1] + col

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        start = self.source_position()
        if tag == 'img' and a.get('src') and 'srcset' not in a:
            self.images.append((start + len('<img'), a['src']))
        if tag == 'body':
            self.body_end = start + len(self.get_starttag_text())
        if tag == 'h1' and self.first_heading is None:
            self.first_heading = start
        if tag == 'header':
            self.header_stack.append((start, bool(set((a.get('class') or '').split()) & {'masthead','atlas-archive-header'})))
        if tag == 'nav':
            self.nav_stack.append({'start':start,'attrs':a,'links':[],'controls':False})
            if a.get('id') == 'atlas-global-nav':
                self.global_count += 1
        if tag in ('button','input','select','form') and self.nav_stack:
            self.nav_stack[-1]['controls'] = True
        if tag == 'a' and self.nav_stack and a.get('href'):
            self.nav_stack[-1]['links'].append(a['href'])
            if self.nav_stack[-1]['attrs'].get('id') == 'atlas-global-nav':
                self.global_links.append(a['href'])

    def handle_endtag(self, tag):
        start = self.source_position()
        end = self.source.find('>', start) + 1
        if tag == 'head':
            self.head_close = start
        if tag == 'header' and self.header_stack:
            begin, is_global = self.header_stack.pop()
            if is_global:
                self.global_headers.append((begin,end))
        if tag == 'nav' and self.nav_stack:
            record = self.nav_stack.pop()
            record['end'] = end
            self.navs.append(record)

def install_navigation(site):
    atlas = site / 'atlas'
    home = atlas / 'index.html'
    home_text = home.read_text(encoding='utf-8')
    # Every menu destination must exist; gallery anchors are real homepage tabs.
    for label, dest in MENU + GALLERIES:
        if dest.startswith('#'):
            assert f'data-tab="{dest[1:]}"' in home_text, (label,dest)
        else:
            assert (atlas / dest / 'index.html').is_file(), (label,dest)
    pages = sorted(atlas.rglob('*.html'))
    assert pages, 'No Atlas HTML pages found'
    for page in pages:
        rel = page.relative_to(atlas).as_posix()
        prefix = '../' * (len(page.relative_to(atlas).parts)-1) or './'
        source = page.read_text(encoding='utf-8')
        if rel in ('circuits-to-genomes/monograph/index.html','circuits-to-genomes/papers/01/index.html'):
            source = source.replace('https://github.com/RandoSY/architectural-economy)',
                                    'https://github.com/RandoSY/circuits-to-genomes/tree/main/papers/01-architectural-economy')
        parsed = NavigationMarkup(source)
        assert parsed.body_end is not None and parsed.head_close is not None, f'Incomplete HTML: {rel}'
        expected = [prefix+d for _,d in MENU+GALLERIES]
        news = ''
        if rel == 'index.html':
            news = '<a class="news-link" href="./whats-new/">What’s New <span id="atlas-unread" hidden></span></a>'
            expected.insert(1, './whats-new/')
        if parsed.global_count:
            assert parsed.global_count == 1 and parsed.global_links == expected, f'Unexpected existing global navigation: {rel}'
            continue
        def link(label,dest,home_link=False):
            current = (rel == (dest+'index.html' if dest else 'index.html')) if not dest.startswith('#') else False
            attrs = (' class="atlas-global-home"' if home_link else '') + (' aria-current="page"' if current else '')
            content = (f'<img src="{html.escape(prefix + "assets/logo.png", quote=True)}" width="26" height="26" alt="">ATLAS · Home' if home_link else html.escape(label))
            return f'<a href="{html.escape(prefix+dest,quote=True)}"{attrs}>{content}</a>'
        nav = '<nav id="atlas-global-nav" aria-label="Project Atlas — full site navigation"><div class="atlas-global-inner">' + link(*MENU[0],home_link=True) + news + '<button type="button" class="atlas-global-toggle" aria-expanded="false" aria-controls="atlas-global-links" hidden>Menu</button><div class="atlas-global-links" id="atlas-global-links">' + ''.join(link(label,dest) for label,dest in MENU[1:]) + '</div></div></nav>'
        nav += """<script>
        (()=>{const nav=document.getElementById('atlas-global-nav'),button=nav.querySelector('button'),links=document.getElementById('atlas-global-links'),mobile=matchMedia('(max-width:640px)');
        function setOpen(open){links.hidden=mobile.matches&&!open;button.setAttribute('aria-expanded',String(!links.hidden));}
        function resize(){if(mobile.matches&&links.contains(document.activeElement))button.focus();setOpen(!mobile.matches);}
        button.hidden=false;nav.classList.add('atlas-menu-ready');resize();
        button.addEventListener('click',()=>setOpen(links.hidden));
        nav.addEventListener('keydown',e=>{if(e.key==='Escape'&&mobile.matches&&!links.hidden){setOpen(false);button.focus();}});
        if(mobile.addEventListener)mobile.addEventListener('change',resize);else mobile.addListener(resize);
        const home=nav.querySelector('.atlas-global-home');
        if(home.hasAttribute('aria-current')){function current(){const hash=location.hash;const selected=hash==='#about'||hash==='#future'?Array.from(links.querySelectorAll('a')).find(a=>a.hash===hash):home;nav.querySelectorAll('a').forEach(a=>a.removeAttribute('aria-current'));selected.setAttribute('aria-current','page');}window.addEventListener('hashchange',current);current();}
        links.addEventListener('click',e=>{if(mobile.matches&&e.target.closest('a')){setOpen(false);if(e.target.closest('a').pathname===location.pathname)button.focus();}});
        })();
        </script>"""

        # Preserve legacy exhibit-specific links and simulator controls. Replace
        # only known site mastheads or an entirely redundant top archive menu.
        edits = []
        for start,end in parsed.global_headers:
            if parsed.first_heading is None or start < parsed.first_heading:
                edits.append((start,end,''))
        canonical = {posixpath.normpath('/atlas/'+d) for _,d in MENU if not d.startswith('#')}
        for old in parsed.navs:
            if old['controls'] or not old['links'] or old['start'] >= (parsed.first_heading or len(source)):
                continue
            if any(a <= old['start'] < b for a,b,_ in edits):
                continue
            # Only remove menus composed solely of global destinations; keep local links.
            urls = []
            for href in old['links']:
                u = urlsplit(href)
                if u.scheme or u.netloc or not u.path or u.fragment:
                    urls.append(None)
                else:
                    target = posixpath.normpath(posixpath.join('/atlas',posixpath.dirname(rel),u.path)) if not u.path.startswith('/') else posixpath.normpath(u.path.removeprefix('/project-atlas'))
                    if target.endswith('/index.html'):
                        target = target[:-11]
                    urls.append(target.rstrip('/') or '/')
            if all(u in canonical for u in urls):
                edits.append((old['start'],old['end'],''))
        # Insert above the page's own title or tool header. Special full-window
        # simulations keep their own controls and allocate space for the menu.
        css = NAV_STYLE
        # Keep handbook utilities with the cover, not as a second site menu.
        # This is a staged HTML-only change, after all PDF rendering.
        if rel.startswith('handbook/'):
            for old in parsed.navs:
                if old['attrs'].get('class') != 'nav':
                    continue
                fragment = source[old['start']:old['end']]
                if 'Download illustrated PDF' not in fragment or 'href="#map"' not in fragment:
                    continue
                cover = re.search(r'<section class="cover"[^>]*>', source[old['end']:])
                if not cover:
                    continue
                fragment = re.sub(r'<a href="\.\./">[^<]*</a>', '', fragment, count=1)
                fragment = fragment.replace('<nav class="nav">', '<nav class="nav handbook-utilities" aria-label="Handbook tools">', 1)
                cover_start = old['end'] + cover.end()
                edits.append((old['start'], old['end'], ''))
                edits.append((cover_start, cover_start, fragment))
                css += '<style>.cover .handbook-utilities{margin:0 0 1.25rem;padding:0 0 .65rem;border-bottom:1px solid #78948a}.cover .handbook-utilities a{color:#fff1ce}.cover .handbook-utilities .action{background:#fff1ce;color:#173d45!important}.cover .handbook-utilities .small{color:#d8e7df}@media print{.handbook-utilities{display:none!important}}</style>'
                break
        if rel == 'lazy-lidar/model.html':
            css += '<style>@media(min-width:901px){body{grid-template-rows:auto 54px minmax(0,1fr) 28px}#atlas-global-nav{margin:0}main>aside{max-height:100%}}</style>'
        if rel == 'teatime/model.html':
            css += '<style>#atlas-global-nav{margin:0}body>.app{flex:1 1 0;min-height:0;height:auto}</style>'
        if rel == 'water-clock/model.html':
            css += '<style>@media(min-width:1051px){body{display:flex;flex-direction:column}body>header,body>.tabs{flex:0 0 auto}body>.app{flex:1 1 0;min-height:0;height:auto;width:100%}.controls{overflow:auto}#atlas-global-nav{margin:0}}</style>'
        edits.extend([(parsed.body_end,parsed.body_end,'\n'+nav+'\n'),(parsed.head_close,parsed.head_close,css+'\n')])
        for start,end,replacement in sorted(edits,reverse=True):
            source = source[:start] + replacement + source[end:]
        check = NavigationMarkup(source)
        assert check.global_count == 1 and check.global_links == expected, f'Incomplete global menu: {rel}'
        assert source[check.body_end:].lstrip().startswith('<nav id="atlas-global-nav"'), f'Menu not first: {rel}'
        page.write_text(source,encoding='utf-8')
    print(f'Global navigation: {len(pages)} HTML pages, {len(MENU)+len(GALLERIES)} links per page, all destinations verified')

from build_atlas_news import build
build(root / "atlas")
install_navigation(root)
assert (root / 'atlas/index.html').read_text(encoding='utf-8').count('id="atlas-unread"') == 1

# Published from the project root. Absolute paths also work for nested stale bookmarks.
(root / '404.html').write_text("""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>Page not found · Project ATLAS</title>
<style>body{font:1.1rem/1.55 system-ui;background:#f4f6ef;color:#173d45;margin:10vh auto;padding:1rem;max-width:36rem}a{display:block;color:#165c59;padding:.65rem 0}h1{line-height:1.15}</style></head>
<body><main><strong>PROJECT ATLAS · 404</strong><h1>We couldn't find that page.</h1>
<p>The address may have changed. Choose a starting point to continue your investigation.</p>
<a href="/project-atlas/atlas/">ATLAS home</a>
<a href="/project-atlas/atlas/exhibits/">Browse exhibits by subject</a>
<a href="/project-atlas/atlas/handbook/">Open the current handbook</a>
</main></body></html>""", encoding='utf-8')

# Some labs route fragments to application states instead of HTML elements.
routes = {
    'atlas/index.html': {'about','future','overview'},
    'atlas/portal-v4.html': {'about','future','overview','experiments','computing','instruments','movement','research'},
    'atlas/neurons-to-silicon/index.html': {'network','or'},
    'atlas/water-clock/model.html': {'water','ramp','bridge','referent'},
    'atlas/minimal-computation-lab/index.html': {'reaction-project'},
    'atlas/cat492/index.html': {'question','compare','infer','ancient','model','living','conclude'},
}

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.refs = []
        self.ids = set()
    def handle_starttag(self, tag, attrs):
        for k,v in attrs:
            if k in ('href','src','poster') and v:
                self.refs.append(v)
            if v and (k == 'id' or (tag == 'a' and k == 'name')):
                self.ids.add(v)

missing = set()
checked = fragments = 0
documents = {}
for page in [root/'404.html', *sorted((root/'atlas').rglob('*.html'))]:
    parser = Links()
    parser.feed(page.read_text(encoding='utf-8'))
    documents[page] = parser
for page, parser in documents.items():
    page_url = public + page.relative_to(root).as_posix()
    for ref in parser.refs:
        raw = urlsplit(ref)
        if raw.scheme or raw.netloc:
            if not ref.startswith(public):
                continue
        if not raw.path and not raw.fragment:
            continue
        url = urlsplit(urljoin(page_url, ref))
        if url.netloc != 'randosy.github.io' or not url.path.startswith('/project-atlas/'):
            missing.add((str(page.relative_to(root)), ref))
            continue
        target = root / unquote(url.path.removeprefix('/project-atlas/'))
        if target.is_dir():
            target = target / 'index.html'
        if target in documents and url.fragment:
            fragments += 1
            name = unquote(url.fragment)
            route = target.relative_to(root).as_posix()
            if name.lower() != 'top' and name not in documents[target].ids and name not in routes.get(route, ()):
                missing.add((str(page.relative_to(root)), ref))
        checked += 1
        if not target.is_file() or target.stat().st_size == 0:
            missing.add((str(page.relative_to(root)), ref))
for page, ref in sorted(missing):
    print(f'::error::{page}: unresolved local reference {ref}')
print(f'Final local link audit: {checked} references including {fragments} HTML fragments, {len(missing)} unresolved')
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
assert tabs == panels == ['overview','about','future'], 'Homepage tab/panel mismatch'
assert 'galleryRoutes={experiments:' in home, 'Legacy gallery bookmarks missing'
assert len(re.findall(r'class="domain-more" href="exhibits/#', home)) == 5, 'Missing five gallery entry points'
assert not re.search(r'<article class="atlas-item"', home), 'Duplicated homepage exhibit catalog'
assert 'Ten places to begin' not in (root / 'atlas/start-here/index.html').read_text(encoding='utf-8'), 'Duplicated beginner exhibit catalog'
assert './exhibits/' in NavigationMarkup(home).global_links and 'Learning pathways' not in home, 'Canonical gallery navigation missing'
assert home.count('id="recursive-inquiry"') == 1, 'Missing or duplicate recursive inquiry section'
about_start = home.index('id="panel-about"')
future_start = home.index('id="panel-future"')
assert about_start < home.index('id="recursive-inquiry"') < future_start, 'Recursive cycle not on About'
assert all(marker in home for marker in ('Atlas Recursive Inquiry Cycle', 'Meter · kilogram · second', 'self-correcting, not merely self-reinforcing', 'recursive-cycle-desc')), 'Incomplete recursive inquiry figure or explanation'
assert 'id="quick-start"' in home and 'href="handbook/"' in home and 'handbook/v2.0.10.html' in home
assert 'from-idea-to-publication/' in home
current_handbook = (root / 'atlas/handbook/index.html').read_text(encoding='utf-8')
assert 'Release v2.33' in current_handbook and 'Coordinated research capstone' in current_handbook
fusion_markers = ('Engineering an Artificial Star', '../fusion/guide/', '../fusion/cir.cu', 'Quadro M4000 remains untested')
missing_fusion_markers = [marker for marker in fusion_markers if marker.casefold() not in current_handbook.casefold()]
assert not missing_fusion_markers, ('Missing Fusion handbook content', missing_fusion_markers)
assert all(marker in current_handbook for marker in ('Predictive BioMathematics', 'GULO', 'id="predictive-biomath"')), 'Missing predictive biological computation capstone'
assert about_start < home.index('id="biological-computation"') < future_start, 'Biological computation section not on About'
versioned_handbook = (root / 'atlas/handbook/v2.33.html').read_text(encoding='utf-8')
# Check the original release files, before staging adds page-specific SEO and active navigation.
source_handbook = Path(__file__).resolve().parents[1] / 'web/atlas/handbook'
assert (source_handbook / 'index.html').read_bytes() == (source_handbook / 'v2.33.html').read_bytes(), 'Current handbook source differs from v2.33'
# Both public pages must retain identical curriculum content; their site menus may differ.
for edition in (current_handbook, versioned_handbook):
    sequence = re.findall(r'<section\b[^>]*\bid="([^"]+)"', edition)
    assert sequence == ['map', 'level-discover', 's1', 's2', 's3', 'level-measure', 's4', 's5', 's6', 's7', 'from-chance-to-knowledge', 'lunar-field', 's12', 'level-build', 's9', 'stored-program', 'apollo', 's10', 'elf-field', 'uno-wokwi', 'tiny-titan', 'silicon-capstone', 'silicon-learning', 'silicon-language', 'silicon-robots', 's8', 'quantum-communication', 's11', 'stellar-gravity', 'fusion-field', 'fusion-evidence', 'fusion-map', 'fusion-timing', 'gkeyll', 'level-apply', 'energy-household', 'energy-trials', 'psychomotor-field', 's13', 'level-investigate', 'capstone', 'capstone-evidence', 'capstone-inquiry', 's14', 'deep-time', 'deep-time-research', 'neurons', 'predictive-biomath', 'cat492', 'open-inquiry', 'pi-stack', 'pi-budget', 'threads', 'flight-lab', 'sky-lab', 'star-lab', 'steward', 'one-dollar-laboratory', 'weact', 'why-uf2', 'sine-lab', 's15', 's16'], 'Check handbook activity order and keep succession last'
for section_id in ('sine-lab', 'pi-stack', 'pi-budget', 'threads', 'flight-lab', 'sky-lab', 'star-lab', 'steward', 'one-dollar-laboratory', 'weact', 'why-uf2', 'quantum-communication', 'energy-household', 'energy-trials', 'from-chance-to-knowledge', 'open-inquiry', 'stellar-gravity', 'fusion-field', 'fusion-evidence', 'fusion-map', 'fusion-timing', 'gkeyll', 'deep-time', 'deep-time-research', 'stored-program', 'tiny-titan', 'cat492', 's14', 'capstone', 'silicon-capstone', 'predictive-biomath', 's15', 's16', 'uno-wokwi', 'apollo', 'neurons'):
    pattern = r'<section\b[^>]*\bid="' + re.escape(section_id) + r'"[^>]*>[\s\S]*?</section>'
    current_section = re.search(pattern, current_handbook)
    archived_section = re.search(pattern, versioned_handbook)
    assert current_section and archived_section and current_section.group() == archived_section.group(), ('Staged handbook section differs', section_id)
assert (root / 'atlas/handbook/Project_Atlas_Successors_Curriculum_Handbook_v2.28.pdf').stat().st_size > 200000
assert (root / 'atlas/handbook/Project_Atlas_Successors_Curriculum_Handbook_v2.33.pdf').stat().st_size > 200000
assert (root / 'atlas/handbook/Project_Atlas_Successors_Curriculum_Handbook_v2.26.pdf').stat().st_size > 200000
assert (root / 'atlas/handbook/Project_Atlas_Successors_Curriculum_Handbook_v2.27.pdf').stat().st_size > 200000
toc_markup = re.search(r'<section\b[^>]*id="map"[^>]*>[\s\S]*?</section>', current_handbook).group()
toc_targets = set(re.findall(r'href="#([^"]+)"', toc_markup))
chapter_targets = set(re.findall(r'<section\b[^>]*id="([^"]+)"', current_handbook)) - {'map'}
assert chapter_targets <= toc_targets, ('Missing handbook contents links', chapter_targets - toc_targets)
assert all(marker in current_handbook for marker in ('From Silicon to Intelligence', 'Make the machine learn', 'Train a miniature language model', 'Express intelligence through action'))
assert 'v2.12' in (root / 'atlas/handbook/v2.12.html').read_text(encoding='utf-8')
assert (root / 'atlas/handbook/Project_Atlas_Successors_Curriculum_Handbook_v2.12.pdf').stat().st_size > 200000
assert 'v2.11' in (root / 'atlas/handbook/v2.11.html').read_text(encoding='utf-8')
assert 'v2.10' in (root / 'atlas/handbook/v2.10.html').read_text(encoding='utf-8')
assert (root / 'atlas/handbook/Project_Atlas_Successors_Curriculum_Handbook_v2.11.pdf').stat().st_size > 200000
expected_pdf = 'https://randosy.github.io/project-atlas/atlas/handbook/Project_Atlas_Successors_Curriculum_Handbook_v2.33.pdf'
for markup in (current_handbook, versioned_handbook):
    assert re.search(r'<a\b[^>]*\bid="handbook-pdf-v226"[^>]*\bhref="' + re.escape(expected_pdf) + r'"[^>]*>Download illustrated PDF · v2\.33</a>', markup), 'Wrong handbook download button'
assert re.search(r'<a\b[^>]*\bid="home-handbook-pdf-v226"[^>]*\bhref="' + re.escape(expected_pdf) + r'"[^>]*>Download PDF · v2\.33</a>', home), 'Wrong homepage handbook download'
# A valid older PDF can pass a broken-link scan. Verify release identity as well.
class HandbookLinks(HTMLParser):
    def handle_starttag(self, tag, attrs):
        if tag != 'a':
            return
        href = dict(attrs).get('href') or ''
        u = urlsplit(urljoin(public + 'atlas/' + rel, href))
        if u.netloc != 'randosy.github.io' or not u.path.startswith('/project-atlas/atlas/handbook/'):
            return
        name = u.path.split('/handbook/')[-1]
        if rel == 'index.html' and name in archive_names:
            return
        assert name in ('', 'index.html', 'v2.33.html', expected_pdf.split('/')[-1]), ('Stale handbook link', rel, href)
        if u.fragment and not name.endswith('.pdf'):
            assert f'id="{u.fragment}"' in current_handbook, ('Missing handbook section', rel, href)
        checked_handbook_links.append((rel, href))

archive_names = set(re.findall(r'href="handbook/(v[0-9.]+\.html)"', re.search(r'<details class="edition-archive">.*?</details>', home, re.S).group()))
checked_handbook_links = []
for page in (root / 'atlas').rglob('*.html'):
    rel = page.relative_to(root / 'atlas').as_posix()
    if rel.startswith('handbook/') and rel not in ('handbook/index.html','handbook/v2.33.html'):
        continue
    markup = page.read_text(encoding='utf-8')
    assert not re.search(r'Handbook v(?!2\.33\b)\d+\.\d+', markup, re.I), ('Stale handbook label', rel)
    HandbookLinks().feed(markup)
print('Current handbook references checked:',len(checked_handbook_links))
# The computing sequence is now checked in its canonical gallery, not a second catalog.
computing_panel = re.search(r'<section class="learning-level" id="computing"[^>]*>[\s\S]*?</section>', directory)
assert computing_panel, 'Missing computing gallery'
panel_text = computing_panel.group()
computing_links = re.findall(r'<h3><a href="([^"]+)"', panel_text)
assert [urlsplit(link).path for link in computing_links] == [
    '../one-bit/', '../von-neumann-1945/', '../apollo/', '../pdp/',
    '../cosmac-elf/', '../smallest-learning-machine/', '../tiny-to-titan/',
    '../silicon-to-intelligence/',
], 'Keep Computing in teaching order from one bit through EDVAC and Apollo to AI'
assert panel_text.index('href="../tiny-to-titan/"') < panel_text.index('href="../silicon-to-intelligence/#start"'), 'Capstone must follow Tiny to Titan'
assert directory.count('class="exhibit-first-move"') == 12, 'Missing or unexpected beginner first-move prompts'
assert [urlsplit(t).path for t in targets].count('../rescuing-the-root/') == 1, 'Missing or duplicate Rescuing the ROOT exhibit'
assert [urlsplit(t).path for t in targets].count('../silicon-to-intelligence/') == 1, 'Missing or duplicate technical capstone exhibit'
assert [urlsplit(t).path for t in targets[-3:]] == ['../deep-time/', '../neurons-to-silicon/', '../cat492/'], 'The closing ATLAS investigation must be the final exhibit'
for name in ('index.html','lab.js','data.js','molecule.html','evidence.html','story.pdf','education.pdf'):
    assert (root / 'atlas/cat492' / name).stat().st_size > 100, name
assert len(set(urlsplit(t).path for t in targets)) == len(targets), 'Duplicate canonical exhibit paths'
for key in ('science','computing','engineering','human','research'):
    group = re.search(r'<section class="learning-level" id="' + key + r'"[^>]*>[\s\S]*?</section>', directory)
    assert group, key
    if key == 'human':
        assert re.search(r'<h3><a href="([^"]+)"', group.group())[1] == '../energy-household/'
    count = len(re.findall(r'<article class="atlas-exhibit[^>]*>', group.group()))
    label = re.search(r'<a href="#' + key + r'"[^>]*>[\s\S]*?<small>(\d+) exhibits</small>', directory)
    assert label and int(label.group(1)) == count, ('Stale gallery count', key, count)
assert f'{len(targets)} public exhibits · one subject home each.' in directory
assert 'n+\' of 27 public exhibits\'' not in directory, 'Stale search count'
assert 'Current illustrated handbook v2.33' in directory
assert 'handbook/v2.11.html">Current' not in directory
for page in ('start-here/index.html','explore/index.html','ideas/index.html','inventory/index.html','tiny-to-titan/index.html','one-bit/index.html','von-neumann-1945/index.html','cuda-genomics/index.html','circuits-to-genomes/index.html','cutebot-scientific-lab/index.html','cutebot-motion-evidence/index.html','continuity/index.html','estate-explorer/index.html'):
    assert 'silicon-to-intelligence/' in (root / 'atlas' / page).read_text(encoding='utf-8'), ('Missing capstone cross-reference', page)
assert 'handbook/#silicon-capstone' in (root / 'atlas/silicon-to-intelligence/index.html').read_text(encoding='utf-8')
assert '../silicon-to-intelligence/' in current_handbook
assert 'v2.33' in (root / 'atlas/portal-v4.html').read_text(encoding='utf-8')
assert (root / 'atlas/silicon-to-intelligence/benchmark.py').is_file()
assert (root / 'atlas/silicon-to-intelligence/matmul.cu').is_file()
assert 'v2.0.10' in (root / 'atlas/handbook/v2.0.10.html').read_text(encoding='utf-8')
print(f'Atlas navigation audit: {len(targets)} unique exhibits, five galleries and {len(tabs)} homepage tabs')

# Pages has served HTTP 200 with empty bodies for individual graphics. Give
# browsers a self-contained source while retaining src for print, links and CSS.
import base64
from functools import lru_cache
import io
import json
from PIL import Image, ImageOps

@lru_cache(maxsize=128)
def image_uri(path, thumbnail=False):
    data = path.read_bytes()
    if not data:
        raise ValueError(f'Empty graphic: {path}')
    kind = {'.jpg':'jpeg', '.jpeg':'jpeg', '.svg':'svg+xml', '.png':'png',
            '.webp':'webp', '.gif':'gif'}[path.suffix.lower()]
    if thumbnail and len(data) > 200_000 and kind != 'svg+xml':
        with Image.open(io.BytesIO(data)) as original:
            preview = ImageOps.exif_transpose(original)
            preview.thumbnail((840, 630))
            buf = io.BytesIO()
            preview.save(buf, format='WEBP', quality=88)
            data, kind = buf.getvalue(), 'webp'
    return 'data:image/' + kind + ';base64,' + base64.b64encode(data).decode('ascii')

def package_graphics(root):
    atlas = root / 'atlas'
    count = 0
    for page in atlas.rglob('*.html'):
        rel = page.relative_to(atlas).as_posix()
        if rel.startswith('handbook/') and rel not in ('handbook/index.html', 'handbook/v2.33.html'):
            continue  # Preserve archived editions.
        source = page.read_text(encoding='utf-8')
        parsed = NavigationMarkup(source)
        edits = []
        page_url = public + page.relative_to(root).as_posix()
        for start, src in parsed.images:
            url = urljoin(page_url, src)
            if not url.startswith(public):
                continue
            asset = root / unquote(urlsplit(url).path.removeprefix('/project-atlas/'))
            card = asset == atlas / 'assets/logo.png' or rel in ('index.html', 'portal-v4.html', 'exhibits/index.html')
            # Keep high-resolution plates separate outside the thumbnail grids.
            if not card and asset.stat().st_size > 350_000:
                continue
            uri = image_uri(asset, thumbnail=card)
            edits.append((start, f' srcset="{uri}"'))
            count += 1
        if rel == 'cat492/index.html':
            # These panels are created on demand, after the visitor selects pH.
            figs = page.parent / 'figures'
            names = ['iron.png'] + [f'{k}{ph}.webp' for k in 'HAD' for ph in (50,60,74,85)]
            data = {name:image_uri(figs / name) for name in names}
            edits.append((parsed.head_close, '<script>window.atlasFigures=' + json.dumps(data) + '</script>'))
        if edits:
            for pos, markup in sorted(edits, reverse=True):
                source = source[:pos] + markup + source[pos:]
            page.write_text(source, encoding='utf-8')
    print(f'Packaged {count} static graphics and 13 interactive CAT492 figures')

package_graphics(root)
