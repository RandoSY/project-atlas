"""Check the source homepage before an exhibit release. Run from any directory."""
from html.parser import HTMLParser
from pathlib import Path


class Overview(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack = []
        self.sections = []
        self.links = []
        self.cards = self.features = self.asides = 0

    def handle_starttag(self, tag, attrs):
        if tag in "area base br col embed hr img input link meta param source track wbr".split():
            return
        a = dict(attrs)
        key = a.get("id") or a.get("class", "").split(" ")[0] or tag
        if self.stack and self.stack[-1] == "atlas-home-v3":
            self.sections.append(key)
        self.stack.append(key)
        if any(k in self.stack for k in ("panel-about", "panel-future", "edition-archive")):
            return
        if "domain-card" in a.get("class", "").split():
            self.cards += 1
        if tag == "aside":
            self.asides += 1
        if tag == "aside" and "investigations" in self.stack:
            self.features += 1
        if tag == "a" and "href" in a:
            self.links.append(a["href"])

    def handle_endtag(self, tag):
        if self.stack:
            self.stack.pop()


def check(html):
    view = Overview()
    view.feed(html)
    expected = "skip-link masthead intro workspace topic-index investigations browse math home-footer".split()
    errors = []
    if view.sections != expected:
        errors.append(f"homepage sections changed: {view.sections}")
    if view.asides != 6:
        errors.append("unexpected homepage banner or missing aside")
    if (view.cards, view.features) != (5, 4):
        errors.append("keep five gallery cards and four featured investigations")
    if len(view.links) != 54:
        errors.append(f"expected 54 links outside About, Future and edition history, found {len(view.links)}")
    for route in ["whats-new/", "exhibits/", "#first-inquiry", "#overview", "#about", "#future",
                  "exhibits/#science", "exhibits/#computing", "exhibits/#engineering",
                  "exhibits/#human", "exhibits/#research", "handbook/"]:
        if route not in view.links:
            errors.append("missing " + route)
    for phrase in ["How much?", "Enough?", "Understand · Use · Extend".upper(),
                   "Inquiry does not require credentials. It requires trying.",
                   "Capture", "Analyze", "Publish", "Experience before equation.",
                   "Need before technology.", "homePosition", "scrollRestoration"]:
        if phrase not in html:
            errors.append("missing " + phrase)
    if errors:
        raise SystemExit("ATLAS homepage check failed. Use the Exhibits directory for additions.\n"
                         + "\n".join(errors))
    print("ATLAS homepage structure, gallery routes and message passed.")


def check_source():
    check((Path(__file__).resolve().parents[1] / "web/atlas/index.html").read_text(encoding="utf-8"))


if __name__ == "__main__":
    check_source()
