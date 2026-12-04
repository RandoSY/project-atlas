#!/usr/bin/env python3
"""Fetch only the public-domain facsimile and require the supplied exact hash."""
import hashlib, pathlib, subprocess, tempfile
root = pathlib.Path(__file__).resolve().parent
target = root / "firstdraftofrepo00vonn.pdf"
expected = "3e229fb12656f92841bbfaf811c40899253ba27748360d6d795b513022404fe9"
url = "https://archive.org/download/firstdraftofrepo00vonn/firstdraftofrepo00vonn.pdf"
with tempfile.TemporaryDirectory() as tmp:
    f = pathlib.Path(tmp) / "scan.pdf"
    if target.exists():
        f.write_bytes(target.read_bytes())
    else:
        subprocess.run(["curl", "--fail", "--location", "--retry", "2", "--connect-timeout", "20", "--max-time", "120", "--output", str(f), url], check=True)
    data = f.read_bytes()
    if len(data) != 7234506 or hashlib.sha256(data).hexdigest() != expected:
        raise SystemExit("Public source does not match the user-supplied archive; no file installed.")
    target.write_bytes(data)
    print("Verified exact 216-page source SHA-256:", expected)
    subprocess.run(["pdftoppm", "-f", "3", "-l", "3", "-singlefile", "-scale-to", "1100", "-jpeg", str(target), str(root / "title-page")], check=True)
    p = root / "index.html"
    s = p.read_text(encoding="utf-8")
    old = '<figure><img src="cover.svg" alt="Editorial illustration of report title and shared memory"><figcaption>Atlas editorial illustration, not a manuscript facsimile.</figcaption></figure>'
    new = '<figure style="margin:0;text-align:center"><a href="firstdraftofrepo00vonn.pdf#page=3"><img style="max-height:480px;width:auto;max-width:100%;object-fit:contain" src="title-page.jpg" alt="Original typewritten EDVAC title page, June 30, 1945, with annotations and National Bureau of Standards stamp"></a><figcaption>Smithsonian Libraries facsimile, PDF page 3 · public domain.</figcaption></figure>'
    if old in s:
        s = s.replace(old, new, 1)
    link = '<p><a href="firstdraftofrepo00vonn.pdf">Read the preserved facsimile (216 pages) →</a> · <a href="firstdraftofrepo00vonn.pdf" download>Download exact original PDF</a></p>'
    anchor = '<p><a href="https://library.si.edu/digital-library/book/firstdraftofrepo00vonn">Smithsonian catalog and viewer →</a></p>'
    if link not in s:
        assert anchor in s
        s = s.replace(anchor, link + anchor, 1)
    p.write_text(s, encoding="utf-8")
