"""Check registered autonomous exhibits against the staged ATLAS release."""
import json
import re
import sys
from html import unescape
from pathlib import Path
from urllib.parse import urljoin

import fitz

BASE = "https://randosy.github.io/project-atlas/atlas/"
REGISTER = Path(__file__).resolve().parents[1] / "docs/autonomous-exhibits/handbook.json"


def require(ok, message):
    if not ok:
        raise SystemExit("Autonomous handbook check failed: " + message)


def block(source, tag, key):
    hits = re.findall(rf"""<{tag}\b[^>]*\sid=["']{re.escape(key)}["'][^>]*>(.*?)</{tag}>""",
                      source, re.I | re.S)
    require(len(hits) == 1, f"expected one {tag} with id {key}")
    return hits[0]


def norm(value):
    return " ".join(value.split()).casefold()


def links(source, folder):
    return {urljoin(BASE + folder, unescape(href)) for href in
            re.findall(r"""<a\b[^>]*\shref=["']([^"']+)["']""", source, re.I)}


def check(root):
    rows = json.loads(REGISTER.read_text(encoding="utf-8"))
    require(rows and len({r["gallery"] for r in rows}) == len(rows),
            "empty register or repeated gallery ID")
    gallery = (root / "exhibits/index.html").read_text(encoding="utf-8")
    book = root / "handbook"
    index = (book / "index.html").read_text(encoding="utf-8")
    names = re.findall(r"""download=["'](Project_Atlas_Successors_Curriculum_Handbook_v[\d.]+\.pdf)["']""", index)
    require(len(set(names)) == 1, "cannot identify current PDF")
    filename = names[0]
    require(BASE + "handbook/" + filename in links(index, "handbook/"), "PDF link mismatch")
    with fitz.open(book / filename) as pdf:
        for row in rows:
            title, key = row["title"], row["section"]
            url = urljoin(BASE + "handbook/", row["href"])
            card = block(gallery, "article", row["gallery"])
            chapter = block(index, "section", key)
            for label, body in [("exhibits/", card), ("handbook/", chapter)]:
                require(norm(title) in norm(unescape(re.sub("<[^>]+>", "", body))),
                        label + " missing " + title)
                require(url in links(body, label), label + " missing " + url)
            require(re.search(r"<(?:img|svg)\b", chapter, re.I), "missing illustration for " + title)
            require(BASE + "handbook/#" + key in links(index, "handbook/"), "missing anchor link for " + key)
            pages = [p.number + 1 for p in pdf if norm(title) in norm(p.get_text())
                     and any(link.get("uri") == url for link in p.get_links())
                     and (p.get_images() or p.get_drawings())]
            require(pages, f"{filename} needs title, graphics and link on one page for {title}")
            print(f"{title} | {filename} | pages {pages} | {url}")


if __name__ == "__main__":
    from check_atlas_home import check_source
    check_source()
    check(Path(sys.argv[1]) / "atlas")
