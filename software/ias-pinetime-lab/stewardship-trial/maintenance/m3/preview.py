#!/usr/bin/env python3
"""M3 restricted, non-executable local HTML template preview. Synthetic only."""
import argparse
import html
import json
import os
from pathlib import Path
import re
import stat
import sys
import tempfile
import xml.etree.ElementTree as ET

MARKER = b"IAS M3 SYNTHETIC PREVIEW ONLY\n"
HEADER = "<!-- IAS_TEMPLATE_SCHEMA:1 -->\n"
MAX_TEMPLATE = 8192
REQUIRED = frozenset({"test_label", "signature", "status", "warning", "summary", "delivery"})
GROUPS = frozenset({"header", "section", "footer"})
LEAVES = frozenset({"h1", "h2", "p"})
TOKEN = re.compile(r"\{\{([a-z_]+)\}\}")
FIELDS = frozenset({
    "schema_version", "test_label", "status", "warning", "identity",
    "sample_count", "delivery", "schedule", "recipients",
})
BUNDLED = HEADER + """<article>
<header><h1>{{test_label}}</h1></header>
<section><p>{{status}}</p><p>{{warning}}</p><p>{{summary}}</p><p>{{delivery}}</p></section>
<footer><p>{{signature}}</p></footer>
</article>
"""


class TemplateError(ValueError):
    pass


def contract_values(contract):
    # Core decides status and warning. No template can alter those decisions,
    # recipients, scheduling or delivery. Refuse incompatible/unsafe contracts.
    if not isinstance(contract, dict) or set(contract) != FIELDS:
        raise ValueError("invalid_contract_fields")
    if type(contract["schema_version"]) is not int or contract["schema_version"] != 1:
        raise ValueError("incompatible_contract_schema")
    if (contract["test_label"] != "TEST ONLY"
        or contract["warning"] != "SYNTHETIC DATA - NOT A REAL IAS REPORT"
        or contract["delivery"] != "offline_capture_only"
        or contract["schedule"] != "manual_preview_only"
        or contract["recipients"] != []):
        raise ValueError("unsafe_contract")
    n = contract["sample_count"]
    identity = contract["identity"]
    if (type(n) is not int or n not in (0, 3)
        or contract["status"] != ("OBSERVATION_PRESENT" if n else "NO_EVIDENCE")
        or (identity is not None and (not isinstance(identity, str) or len(identity) > 256))):
        raise ValueError("invalid_synthetic_values")
    return {
        "test_label": contract["test_label"],
        "signature": "Reporting computer: " + (identity if identity else "Unavailable"),
        "status": "Status: " + contract["status"],
        "warning": contract["warning"],
        "summary": f"Synthetic sample count: {n}",
        "delivery": "Offline preview only - no send, no scheduled delivery",
    }


def compile_template(raw):
    if len(raw.encode("utf-8")) > MAX_TEMPLATE:
        raise TemplateError("template_too_large")
    if not raw.startswith(HEADER):
        raise TemplateError("incompatible_template_schema")
    body = raw[len(HEADER):]
    # XML is used only for well-formed structure; no DTD, directives, comments,
    # entities, or user HTML attributes, including style and event handlers.
    if "<!" in body or "<?" in body or "&" in body:
        raise TemplateError("forbidden_markup")
    try:
        root = ET.fromstring(body)
    except ET.ParseError as exc:
        raise TemplateError("malformed_template") from exc
    seen = []

    def check_container(node, kinds):
        if node.attrib or (node.text or "").strip() or (node.tail or "").strip():
            raise TemplateError("forbidden_markup")
        if not len(node) or any(child.tag not in kinds for child in node):
            raise TemplateError("forbidden_markup")

    if root.tag != "article":
        raise TemplateError("forbidden_markup")
    check_container(root, GROUPS)
    for group in root:
        check_container(group, LEAVES)
        for leaf in group:
            if leaf.attrib or len(leaf) or (leaf.tail or "").strip():
                raise TemplateError("forbidden_markup")
            matched = TOKEN.fullmatch((leaf.text or "").strip())
            if not matched or matched[1] not in REQUIRED:
                raise TemplateError("unknown_or_literal_text")
            seen.append(matched[1])
    if len(seen) != len(REQUIRED) or set(seen) != REQUIRED:
        raise TemplateError("required_fields_missing_or_duplicated")
    return root


def emit(root, values):
    # Serialize only validated literal tag names. All data are escaped into
    # leaf text (never attributes, markup, CSS, URLs, or code).
    def walk(node):
        if node.tag in LEAVES:
            key = TOKEN.fullmatch(node.text.strip())[1]
            inner = html.escape(values[key], quote=True)
        else:
            inner = "".join(walk(child) for child in node)
        return f"<{node.tag}>{inner}</{node.tag}>"

    return walk(root)


def fixture_root(raw):
    p = Path(raw)
    if (not p.is_absolute() or p.parent != Path(tempfile.gettempdir()).resolve()
        or not re.fullmatch(r"ias-m3-[a-zA-Z0-9_-]+", p.name)
        or p.is_symlink() or not p.is_dir()):
        raise ValueError("not_a_disposable_fixture")
    marker = p / ".fixture"
    if marker.is_symlink() or not marker.is_file() or marker.read_bytes() != MARKER:
        raise ValueError("fixture_marker_missing")
    return p


def load_template(root):
    p = root / "report.html"
    try:
        # Fixed basename and no symlinks, regular file, bounded read.
        fd = os.open(p, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(fd, "rb") as f:
            if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):
                raise TemplateError("template_not_regular")
            raw = f.read(MAX_TEMPLATE + 1)
        if len(raw) > MAX_TEMPLATE:
            raise TemplateError("template_too_large")
        try:
            return raw.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise TemplateError("template_not_utf8") from exc
    except FileNotFoundError as exc:
        raise TemplateError("template_missing") from exc
    except OSError as exc:
        raise TemplateError("template_unreadable") from exc


def preview(root, contract):
    values = contract_values(contract)
    try:
        tree = compile_template(load_template(root))
        diagnostic = None
    except TemplateError as exc:
        # A bundled, validated fallback, not the malformed input.
        diagnostic = str(exc)
        tree = compile_template(BUNDLED)
    notice = "" if diagnostic is None else (
        "<p><strong>Template fallback: " + html.escape(diagnostic) + "</strong></p>"
    )
    document = ("<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\">"
                "<title>IAS synthetic preview</title></head><body>" + notice
                + emit(tree, values) + "</body></html>")
    return {"template": "external" if diagnostic is None else "bundled",
            "diagnostic": diagnostic, "contract": contract, "html": document}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixture", help="disposable marked temp root; report.html only")
    args = parser.parse_args()
    try:
        root = fixture_root(args.fixture)
        raw = sys.stdin.buffer.read(8193)
        if len(raw) > 8192:
            raise ValueError("contract_too_large")
        result = preview(root, json.loads(raw))
    except (OSError, ValueError) as exc:
        print(json.dumps({"result": "REFUSED", "error": str(exc)}))
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
