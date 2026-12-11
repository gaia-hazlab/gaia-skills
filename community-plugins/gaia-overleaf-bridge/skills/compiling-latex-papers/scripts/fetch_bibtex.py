#!/usr/bin/env python3
"""Fetch BibTeX for DOIs and arXiv ids from their registries, with the key you choose.

    fetch_bibtex.py key=doi:10.1002/qj.3803 key2=arXiv:2412.00568 [...] [--out refs.bib [--replace]]
    fetch_bibtex.py --check refs.bib        # list cited-but-missing and unused keys against .tex/.md files

For each identifier: BibTeX from https://doi.org/<doi> (content negotiation, the registry's own
record; arXiv ids go through their DataCite DOI 10.48550/arXiv.<id>), the citation key replaced,
non-ASCII letters written as LaTeX accents, page ranges written with --, and a url field. The
registry's title, first author and year are printed so a person can confirm it is the intended
work; nothing is invented. Web pages and reports without a DOI must be written by hand.
Titles and journal names: HTML markup from the registry becomes LaTeX (<i> \\textit, <sub>
\\textsubscript, ...; other tags dropped) and & % # _ $ are escaped (math spans $...$ kept).
An arXiv version (2306.08754v4) is kept as eprint = {2306.08754v4}; the DOI has no version.
--out refuses a key already in the file unless --replace is given (the old entry is then removed).
A failed identifier is reported and skipped; the others are still written; exit code 1.
Only the identifiers are sent, with a generic User-Agent.
"""
import argparse
import html
import http.client
import json
import re
import sys
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

UA = "overleaf-bridge/0.1 (bibliography fetch)"
ACCENTS = {"\u0301": "'", "\u0300": "`", "\u0302": "^", "\u0308": '"', "\u0303": "~", "\u0304": "=", "\u0307": ".",
           "\u030c": "v", "\u0306": "u", "\u030b": "H", "\u0327": "c", "\u0328": "k"}
SPECIAL = {"ß": r"{\ss}", "ø": r"{\o}", "Ø": r"{\O}", "æ": r"{\ae}", "Æ": r"{\AE}", "å": r"{\aa}", "Å": r"{\AA}",
           "ł": r"{\l}", "Ł": r"{\L}", "œ": r"{\oe}", "Œ": r"{\OE}", "ı": r"{\i}", "–": "--", "—": "---",
           "‐": "-", "‑": "-", "’": "'", "‘": "`", "“": "``", "”": "''", "\u00a0": " "}


def latexify(text):
    out = []
    for ch in text:
        if ord(ch) < 128:
            out.append(ch)
        elif ch in SPECIAL:
            out.append(SPECIAL[ch])
        else:
            d = unicodedata.normalize("NFD", ch)
            base, marks = d[0], d[1:]
            if len(marks) == 1 and marks in ACCENTS and ord(base) < 128:
                b = r"\i" if base == "i" else base
                out.append("{\\%s{%s}}" % (ACCENTS[marks], b) if ACCENTS[marks].isalpha() else "{\\%s%s}" % (ACCENTS[marks], b))
            else:
                out.append(ch)        # left as is; reported below
    return "".join(out)


def get(url, accept):
    req = urllib.request.Request(url, headers={"Accept": accept, "User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8")


def arxiv_version(ident):
    """'2306.08754v4' for an arXiv identifier that names a version, else None."""
    ident = ident.strip()
    bare = ident.split(":", 1)[1] if ident.lower().startswith("arxiv:") else ident
    m = re.match(r"^(\d{4}\.\d{4,5}|[a-z-]+(?:\.[A-Z]{2})?/\d{7})(v\d+)$", bare.strip())
    return m.group(1) + m.group(2) if m else None


def to_doi(ident):
    ident = ident.strip()
    low = ident.lower()
    if low.startswith("arxiv:"):
        return "10.48550/arXiv." + re.sub(r"v\d+$", "", ident.split(":", 1)[1].strip())
    for p in ("doi:", "https://doi.org/", "http://doi.org/", "https://dx.doi.org/"):
        if low.startswith(p):
            return ident[len(p):]
    if re.match(r"^10\.\d{4,9}/", ident):
        return ident
    if re.match(r"^\d{4}\.\d{4,5}(v\d+)?$", ident):
        return "10.48550/arXiv." + re.sub(r"v\d+$", "", ident)
    raise ValueError(f"not a DOI or arXiv id: {ident}")


MONTHS = {m[:3].lower(): m[:3].lower() for m in ("january february march april may june july august september "
                                                   "october november december").split()}
DROP = {"keywords", "copyright", "abstract", "language", "issn_print"}
TEXT_FIELDS = {"title", "booktitle", "journal", "series", "publisher", "note", "howpublished",
               "institution", "organization", "school"}
TAGS = {"i": r"\textit{", "em": r"\textit{", "b": r"\textbf{", "strong": r"\textbf{",
        "sub": r"\textsubscript{", "sup": r"\textsuperscript{"}


def html_to_latex(text):
    """Registry markup (<i>, <sub>, <scp>, MathML ...) to LaTeX; unknown tags are dropped."""
    def tag(m):
        close, name = m.group(1) == "/", m.group(2).lower()
        if name in TAGS:
            return "}" if close else TAGS[name]
        return ""
    text = re.sub(r"<(/?)([A-Za-z][\w:.-]*)(?:\s[^<>]*)?/?>", tag, text)
    return html.unescape(text)


def escape_specials(text):
    """Escape & % # _ $ not already escaped; balanced $...$ spans are kept as math."""
    dollars = [m.start() for m in re.finditer(r"(?<!\\)\$", text)]
    spans = list(zip(dollars[::2], dollars[1::2])) if len(dollars) % 2 == 0 else []
    out, i = [], 0
    for a, b in spans + [(len(text), len(text))]:
        seg = re.sub(r"(?<!\\)([&%#_$])", r"\\\1", text[i:a])
        out.append(seg + text[a:b + 1])
        i = b + 1
    return "".join(out)


def clean_text_field(value):
    """Apply html_to_latex and escape_specials inside a braced or quoted field value."""
    if len(value) >= 2 and value[0] + value[-1] in ("{}", '""'):
        return value[0] + escape_specials(html_to_latex(value[1:-1])) + value[-1]
    return value


def parse_entry(text):
    """Split one BibTeX entry into (type, [(field, raw value)]); values keep their braces or quotes."""
    m = re.match(r"\s*@(\w+)\s*\{\s*[^,]*,", text)
    if not m:
        raise ValueError("registry did not return BibTeX")
    i, fields = m.end(), []
    while True:
        f = re.compile(r"\s*,?\s*([A-Za-z_][\w-]*)\s*=\s*").match(text, i)
        if not f:
            break
        i = f.end()
        if text[i] == "{":
            depth, j = 0, i
            while j < len(text):
                depth += {"{": 1, "}": -1}.get(text[j], 0)
                j += 1
                if depth == 0:
                    break
        elif text[i] == '"':
            j = text.index('"', i + 1) + 1
        else:
            j = re.compile(r"[^,}\s]+").match(text, i).end()
        fields.append((f.group(1).lower(), text[i:j].strip()))
        i = j
    return m.group(1).lower(), fields


def normalize(text, key, doi, eprint=None):
    kind, fields = parse_entry(text)
    if eprint:
        fields = [(n, v) for n, v in fields if n not in ("eprint", "archiveprefix")]
        fields += [("eprint", "{%s}" % eprint), ("archiveprefix", "{arXiv}")]
    out, seen = [], set()
    for name, value in fields:
        if name in DROP or name in seen:
            continue
        seen.add(name)
        if name == "url":
            value = "{https://doi.org/%s}" % doi if "doi.org" in value else value
        elif name == "month":
            bare = value.strip('{}"').lower()[:3]
            value = MONTHS.get(bare, value)
        elif name == "pages":
            value = re.sub(r"\s*[-–—]+\s*", "--", value)
        elif name == "doi":
            value = "{%s}" % doi
        elif name in TEXT_FIELDS:
            value = clean_text_field(value)
        out.append((name, value))
    if "url" not in seen:
        out.append(("url", "{https://doi.org/%s}" % doi))
    width = max(len(n) for n, _ in out)
    return "@%s{%s,\n" % (kind, key) + ",\n".join(f"  {n.ljust(width)} = {v}" for n, v in out) + "\n}"


def fetch(key, ident):
    doi, eprint = to_doi(ident), arxiv_version(ident)
    url = "https://doi.org/" + urllib.parse.quote(doi, safe="/:.()-_;")
    bib = get(url, "application/x-bibtex; charset=utf-8").strip()
    meta = json.loads(get(url, "application/vnd.citationstyles.csl+json"))
    bib = latexify(normalize(bib, key, doi, eprint))
    leftover = sorted({c for c in bib if ord(c) > 127} | ({"<"} if "<" in bib else set()))
    authors = meta.get("author") or [{}]
    first = authors[0].get("family") or authors[0].get("literal") or "?"
    issued = (meta.get("issued") or {}).get("date-parts") or [[None]]
    title = meta.get("title")
    title = title[0] if isinstance(title, list) and title else title
    return bib, {"key": key, "doi": doi, "title": title, "first_author": first, "year": issued[0][0],
                 "container": meta.get("container-title"), "non_ascii_left": "".join(leftover),
                 "eprint": eprint}


def cited_keys(folder):
    """(keys, nocite_all): keys cited in the folder's .tex files; markdown (pandoc @key) only when no
    .tex cites anything. nocite_all is True when a .tex has \\nocite{*} (every entry counts as cited)."""
    keys, star = cited_in(folder.rglob("*.tex"))
    if keys or star:
        return keys, star
    return cited_in(folder.rglob("*.md"))


CITE = re.compile(r"\\(?:[a-zA-Z]*[cC]ite[a-zA-Z]*|nocite)\*?(?:\s*\[[^\]]*\]){0,2}\s*\{([^}]*)\}")
PANDOC = re.compile(r"(?<![\w.@])@\{?([A-Za-z0-9_][\w:.#$%&+?<>~/-]*)")


def cited_in(paths):
    keys, star = set(), False
    for p in paths:
        t = p.read_text(errors="ignore")
        if p.suffix == ".tex":
            t = re.sub(r"(?<!\\)%.*", "", t)          # TeX comments, including %-joined lines
        for g in CITE.findall(t):
            for k in g.split(","):
                k = k.strip().strip("%").strip()
                if k == "*":
                    star = True
                elif k:
                    keys.add(k)
        if p.suffix == ".md":
            keys |= {k.rstrip(".:;,?/-}") for k in PANDOC.findall(t)} - {""}
    return keys, star


def entry_spans(text):
    """{lowercased key: (start, end)} for each @type{key, ...} entry in a .bib text."""
    spans = {}
    for m in re.finditer(r"^[ \t]*@\w+\s*\{\s*([^,\s]+)\s*,", text, re.M):
        depth, j = 0, text.index("{", m.start())
        while j < len(text):
            depth += {"{": 1, "}": -1}.get(text[j], 0)
            j += 1
            if depth == 0:
                break
        spans.setdefault(m.group(1).lower(), (m.start(), j))
    return spans


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("pairs", nargs="*", help="key=identifier (DOI, doi:..., https://doi.org/..., arXiv:..., or bare arXiv id)")
    ap.add_argument("--out", help="append entries to this .bib file (default: print)")
    ap.add_argument("--replace", action="store_true",
                    help="with --out: replace an entry whose key is already in the file (default: refuse)")
    ap.add_argument("--check", metavar="BIB", help="compare a .bib file with the keys cited in its folder")
    a = ap.parse_args()
    if a.check:
        bib = Path(a.check)
        have = set(re.findall(r"^\s*@\w+\s*\{\s*([^,\s]+)\s*,", bib.read_text(errors="ignore"), re.M))
        cited, star = cited_keys(bib.parent)
        print(f"{len(cited)} cited, {len(have)} in {bib.name}")
        print("cited but missing: " + (", ".join(sorted(cited - have)) or "none"))
        if star:
            print("in the .bib but not cited: n/a (\\nocite{*} cites every entry)")
        else:
            print("in the .bib but not cited: " + (", ".join(sorted(have - cited)) or "none"))
        return 1 if cited - have else 0
    if not a.pairs:
        ap.error("give key=identifier pairs, or --check")
    if a.replace and not a.out:
        ap.error("--replace needs --out")
    old = Path(a.out).read_text(errors="ignore") if a.out and Path(a.out).exists() else ""
    spans = entry_spans(old)
    entries, failed, taken, replaced = [], 0, set(), []
    for pair in a.pairs:
        key, _, ident = pair.partition("=")
        key, ident = key.strip(), ident.strip()
        if not key or not ident:
            print(f"skip {pair!r}: expected key=identifier", file=sys.stderr); failed += 1; continue
        if key.lower() in taken:
            print(f"skip {key}: key given twice on the command line", file=sys.stderr); failed += 1; continue
        if key.lower() in spans and not a.replace:
            print(f"refused {key}: key already in {a.out}; remove or edit the old entry first, "
                  f"or rerun with --replace", file=sys.stderr); failed += 1; continue
        try:
            bib, info = fetch(key, ident)
        except (OSError, http.client.HTTPException, ValueError) as e:  # URLError, timeouts, resets, bad BibTeX
            print(f"FAILED {key} ({ident}): {type(e).__name__}: {e}", file=sys.stderr); failed += 1; continue
        taken.add(key.lower())
        if key.lower() in spans:
            replaced.append(key.lower())
        entries.append(bib)
        print(f"{key}: {info['first_author']} {info['year']}, \"{info['title']}\""
              + (f", {info['container']}" if info["container"] else "") + f" [doi {info['doi']}]", file=sys.stderr)
        if info["non_ascii_left"]:
            print(f"  check by hand, characters left as is: {info['non_ascii_left']}", file=sys.stderr)
        if info["eprint"]:
            print(f"  note: version kept as eprint = {{{info['eprint']}}}; the DOI {info['doi']} names no "
                  f"version (the registry has one DOI for all versions)", file=sys.stderr)
    text = "\n\n".join(entries) + ("\n" if entries else "")
    if a.out:
        if replaced:
            for s, e in sorted((spans[k] for k in replaced), reverse=True):
                old = old[:s] + old[e:]
            old = re.sub(r"\n{3,}", "\n\n", old).lstrip("\n")
            Path(a.out).write_text(old)
            print(f"replaced {len(replaced)} existing entries in {a.out}: {', '.join(replaced)}", file=sys.stderr)
        if entries:
            with open(a.out, "a") as f:
                f.write(("\n" if Path(a.out).exists() and Path(a.out).read_text().strip() else "") + text)
        print(f"appended {len(entries)} entries to {a.out}", file=sys.stderr)
    else:
        sys.stdout.write(text)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
