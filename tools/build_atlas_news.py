"""Build the public archive, unread index and RSS from one merged release list."""
from pathlib import Path
from datetime import date, datetime, timezone
from email.utils import format_datetime
from html import escape
from urllib.parse import urljoin, urlsplit
import sys
import json
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
BASE = 'https://randosy.github.io/project-atlas/atlas/'
REGISTER = ROOT / 'docs/autonomous-exhibits/handbook.json'


def build(atlas, register=REGISTER):
    folder = atlas / 'whats-new'
    rows = json.loads((folder / 'history.json').read_text(encoding='utf-8'))
    for entry in json.loads(register.read_text(encoding='utf-8')):
        url = urljoin(BASE + 'handbook/', entry['href'])
        if not url.startswith(BASE):
            raise ValueError('Expected local ATLAS exhibit')
        rows.append(dict(path=url[len(BASE):], kind='Exhibit',
                         **{k: entry[k] for k in ('date','title','summary','image')}))
    rows.sort(key=lambda row: row['date'], reverse=True)
    channel = ET.Element('channel')
    rss = ET.Element('rss', version='2.0')
    rss.append(channel)
    def field(parent, key, text):
        ET.SubElement(parent, key).text = text
    field(channel, 'title', 'Project ATLAS | What’s New')
    field(channel, 'link', BASE + 'whats-new/')
    field(channel, 'description', 'New investigations, extensions and essays by Project ATLAS.')
    field(channel, 'language', 'en-US')
    cards, ids = [], set()
    for r in rows:
        day = date.fromisoformat(r['date'])
        if not all(r[key].strip() for key in ('title','summary','kind','path','image')):
            raise ValueError('Incomplete ATLAS update')
        for target in (r['path'], r['image']):
            parts = urlsplit(target)
            if parts.scheme or parts.netloc or target.startswith('/') or '..' in parts.path.split('/'):
                raise ValueError(target)
            file = atlas / parts.path
            if file.is_dir():
                file = file / 'index.html'
            if not file.is_file():
                raise FileNotFoundError(file)
            if parts.fragment and not any('id='+q+parts.fragment+q in file.read_text(encoding='utf-8') for q in ('"', "'")):
                raise ValueError('Missing anchor: '+target)
        uid = r['date'] + '/' + r['path']
        if uid in ids:
            raise ValueError('Duplicate update: '+uid)
        ids.add(uid)
        r['id'] = uid
        item = ET.SubElement(channel, 'item')
        field(item,'title',r['title'])
        field(item,'link',BASE + r['path'])
        ET.SubElement(item,'guid',isPermaLink='false').text = 'atlas/' + uid
        field(item,'category',r['kind'])
        field(item,'description',r['summary'])
        field(item,'pubDate',format_datetime(datetime(day.year,day.month,day.day,5,tzinfo=timezone.utc),usegmt=True))
        v = {k: escape(value) for k,value in r.items()}
        cards.append(f"""<article data-day="{day}" data-news="{v['id']}">
<img src="../{v['image']}" width="240" height="146" alt="" loading="lazy">
<div><div class="meta"><time datetime="{day}">{day:%b} {day.day}, {day.year}</time> · {v['kind']}</div>
<h2><a href="../{v['path']}">{v['title']}</a></h2><p>{v['summary']}</p></div></article>""")
    page = (folder / 'page.tpl').read_text(encoding='utf-8')
    if page.count('<!--CARDS-->') != 1 or not rows:
        raise ValueError('Missing archive entries or template slot')
    (folder / 'index.html').write_text(page.replace('<!--CARDS-->', '\n'.join(cards)), encoding='utf-8')
    (folder / 'whats-new.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
    ET.indent(rss)
    ET.ElementTree(rss).write(folder / 'feed.xml',encoding='utf-8',xml_declaration=True)
    if len(ET.parse(folder / 'feed.xml').findall('./channel/item')) != len(rows):
        raise ValueError('RSS count mismatch')
    print(f'ATLAS archive and RSS verified for {len(rows)} updates')


if __name__ == '__main__':
    build(Path(sys.argv[1]))
