#!/usr/bin/env python3
"""Compile a LaTeX paper folder in a scratch copy and explain what will break on Overleaf.

    compile_check.py <folder> [--main manuscript.tex] [--json] [--keep]

Runs pdflatex, bibtex (biber for biblatex papers), pdflatex, pdflatex on a copy of the folder
(the folder itself is never written; shell escape is always off), then reads the .log and .blg
files and reports, with a suggested fix for each: missing class or style files (and whether TeX
Live has them, which is what Overleaf runs), undefined citations and references, BibTeX and Biber
errors and warnings, and known traps such as a class that loads apacite while the text uses
natbib's \\citep/\\citet. --main may name a file in a subfolder; LaTeX then runs in that subfolder.
Exit code 0 when the PDF was written with no errors and no undefined citations, 1 otherwise,
2 when pdflatex, or the bibtex or biber the paper needs, is not found.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

# Files that journals ship inside their template zip, not in TeX Live; Overleaf will not have them
# unless they are uploaded. Value: commands that show the package is actually used.
TEMPLATE_ONLY = {
    "trackchanges.sty": [r"\added", r"\deleted", r"\replaced", r"\note", r"\annote"],
}


FAILING_KINDS = ("missing class", "missing package", "citation commands", "undefined command",
                 "undefined citations", "latex error", "bibtex error", "biber error", "timeout")


class ToolMissing(Exception):
    pass


def run(cmd, cwd, timeout=180):
    try:
        return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout,
                              stdin=subprocess.DEVNULL, errors="replace")
    except subprocess.TimeoutExpired:
        return None
    except FileNotFoundError:
        raise ToolMissing(cmd[0])


def read(p):
    """Text of a file, or "" when it cannot be read (broken symlink, permissions, a folder)."""
    try:
        return p.read_text(errors="ignore")
    except OSError:
        return ""


def strip_comments(text):
    return re.sub(r"(?<!\\)%.*", "", text)


def bib_tool(src_text):
    """'biber', 'bibtex' or None: which bibliography program the source needs."""
    s = strip_comments(src_text)
    m = re.search(r"\\usepackage\s*(\[[^\]]*\])?\s*\{biblatex\}", s)
    if m or re.search(r"\\addbibresource\s*[\[{]", s):
        return "bibtex" if m and re.search(r"backend\s*=\s*bibtex", m.group(1) or "") else "biber"
    if re.search(r"\\bibliography\s*\{", s):
        return "bibtex"
    return None


def find_main(folder, main, given=None):
    """Path of the main .tex relative to folder (may include a subfolder).

    given: the folder as the person typed it, so that an absolute --main written with the same
    unresolved prefix (for example /tmp rather than /private/tmp) is recognised."""
    if main:
        # Lexical check: '../x.tex' is refused, but a symlink inside the folder that points
        # elsewhere is accepted (the scratch copy follows it).
        for b in (folder, given):
            if b is None:
                continue
            base = os.path.normpath(os.path.abspath(str(b)))
            p = os.path.normpath(os.path.join(base, main))
            if p != base and p.startswith(base.rstrip(os.sep) + os.sep):
                break
        else:
            sys.exit(f"{main} is not inside {folder}")
        if not os.path.isfile(p):
            sys.exit(f"{main} not found in {folder}")
        return Path(os.path.relpath(p, base)).as_posix()
    cands = []
    for p in sorted(folder.glob("*.tex")):
        text = read(p)
        if re.search(r"^\s*\\documentclass", text, re.M) and "\\begin{document}" in text:
            cands.append(p)
    for pref in ("main.tex", "manuscript.tex", "paper.tex"):
        for p in cands:
            if p.name == pref:
                return p.name
    if len(cands) == 1:
        return cands[0].name
    sys.exit("Cannot tell which .tex is the main document" + (f" among {[p.name for p in cands]}" if cands else "")
             + "; pass --main.")


def kpse(name):
    if not shutil.which("kpsewhich"):
        return None
    r = run(["kpsewhich", name], ".")
    return (r.stdout.strip() or None) if r else None


def diagnose(work, main, src_text):
    stem = Path(main).stem
    log = (work / f"{stem}.log").read_text(errors="replace") if (work / f"{stem}.log").exists() else ""
    blg = (work / f"{stem}.blg").read_text(errors="replace") if (work / f"{stem}.blg").exists() else ""
    issues = []

    def add(kind, detail, fix):
        if not any(i["kind"] == kind and i["detail"] == detail for i in issues):
            issues.append({"kind": kind, "detail": detail, "fix": fix})

    for name in re.findall(r"File [`']([^']+)' not found", log):
        in_tex = kpse(name)
        if name.endswith(".cls"):
            add("missing class", name, f"Put {name} (from the journal's LaTeX template) in the folder; on Overleaf, upload it."
                if not in_tex else f"{name} is in local TeX but was not found; check the \\documentclass name.")
        elif name in TEMPLATE_ONLY:
            used = [c for c in TEMPLATE_ONLY[name] if c + "{" in src_text]
            add("missing package", name,
                (f"{name} ships only inside the journal template, not in TeX Live. " +
                 (f"The text uses {', '.join(used)}: upload {name} with the paper."
                  if used else f"Nothing in the text uses it: delete \\usepackage{{{Path(name).stem}}}.")))
        else:
            add("missing package", name, f"{name} is not in TeX Live here" + ("" if in_tex is None else " (kpsewhich found it: check the name)")
                + ". Upload it with the paper, or remove the \\usepackage line if unused.")

    undefined_cs = re.findall(r"! Undefined control sequence\.\s*\nl\.\d+ .*?(\\[A-Za-z@]+)\s*\n", log)
    loads_apacite = ("apacite" in log) or ("apacite" in src_text)
    for cs in sorted(set(undefined_cs)):
        if cs in (r"\citep", r"\citet", r"\citealp", r"\citeauthor") and loads_apacite:
            add("citation commands", cs,
                "The class loads apacite, which does not define natbib's \\citep/\\citet. Add "
                "\\PassOptionsToPackage{natbibapa}{apacite} on the line before \\documentclass.")
        else:
            add("undefined command", cs, f"{cs} is not defined: load the package that provides it or fix the spelling.")

    cites = sorted(set(re.findall(r"Citation [`']([^']+)' (?:on page \d+ )?undefined", log)))
    if cites:
        add("undefined citations", ", ".join(cites),
            "These keys are not in the .bib file (or BibTeX/Biber did not run): add them, or fix the key spelling.")
    elif "Please (re)run Biber" in log or "There were undefined citations" in log:
        add("undefined citations", "Biber output missing or stale" if "Please (re)run Biber" in log else "see the .log",
            "LaTeX still has unresolved citations: read the Biber/BibTeX messages in the .blg and fix the .bib or the keys.")
    refs = sorted(set(re.findall(r"Reference [`']([^']+)' on page \d+ undefined", log)))
    if refs:
        add("undefined references", ", ".join(refs), "Add the missing \\label or fix the \\ref name.")
    if "I found no \\citation commands" in blg:
        add("bibtex", "no \\citation commands",
            "BibTeX saw no citations: the citation commands failed in LaTeX (see the issues above) or the text cites nothing.")
    m = re.search(r"I couldn't open style file (\S+)", blg)
    if m:
        add("bibtex", m.group(1), f"Bibliography style {m.group(1)} is missing: upload the .bst or pick a style TeX Live has.")
    for w in re.findall(r"^Warning--(.*)$", blg, re.M):
        add("bibtex warning", w.strip(), "Fix the .bib entry named in the warning.")
    for e in re.findall(r"^(?:Repeated entry|I was expecting|.*---line \d+ of file \S+).*$", blg, re.M):
        add("bibtex error", e.strip(), "Fix the .bib entry at that line; for a repeated key, delete the stale entry.")
    if re.search(r"\(There (?:was|were) \d+ error messages?\)", blg) and not any(i["kind"] == "bibtex error" for i in issues):
        add("bibtex error", "see the .blg", "BibTeX reported errors: read the .blg.")
    for e in re.findall(r"^\[\d+\] .*?ERROR - (.*)$", blg, re.M):
        add("biber error", e.strip(), "Fix the .bib file or the \\addbibresource line named in the error.")
    for e in re.findall(r"^! (?!Undefined control sequence)(.*)$", log, re.M):
        if "Emergency stop" in e or "==> Fatal error" in e or re.search(r"File [`'][^']+' not found", e):
            continue
        add("latex error", e.strip(), "See the line reported in the log.")
    pages = re.search(r"Output written on \S+ \((\d+) pages?", log)
    return issues, (int(pages.group(1)) if pages else 0)


def is_ok(issues, pages):
    return pages > 0 and not any(i["kind"] in FAILING_KINDS for i in issues)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("folder")
    ap.add_argument("--main", help="main .tex file name (default: detected)")
    ap.add_argument("--json", action="store_true", help="machine-readable report")
    ap.add_argument("--keep", action="store_true", help="keep the scratch build folder and print its path")
    a = ap.parse_args()
    folder = Path(a.folder).resolve()
    if not folder.is_dir():
        sys.exit(f"{folder} is not a folder")
    if not shutil.which("pdflatex"):
        print("pdflatex not found: install TeX Live (or MacTeX) to check compilation locally.", file=sys.stderr)
        return 2
    main_tex = find_main(folder, a.main, a.folder)
    main_rel = Path(main_tex)
    stem = main_rel.stem
    tmp = Path(tempfile.mkdtemp(prefix="compile_check_"))
    work = tmp / "paper"
    finished = False
    try:
        # Symlinks are followed (so LaTeX never writes through a link into the real folder);
        # dangling ones are skipped.
        shutil.copytree(folder, work, ignore_dangling_symlinks=True,
                        ignore=shutil.ignore_patterns(".git", "*.aux", "*.bbl", "*.bcf", "*.blg", "*.log", "*.out", "*.run.xml"))
        src_text = "\n".join(read(p) for p in work.rglob("*.tex"))
        tool = bib_tool(src_text)
        if tool and not shutil.which(tool):
            print(f"{tool} not found: the paper needs it for its bibliography; install it with TeX Live (or MacTeX).",
                  file=sys.stderr)
            return 2
        cwd = work / main_rel.parent
        latex = ["pdflatex", "-no-shell-escape", "-interaction=nonstopmode"]
        steps = [latex + ["-file-line-error", main_rel.name]]
        if tool:
            steps.append([tool, stem])
        steps += [latex + [main_rel.name]] * 2
        timed_out = None
        for cmd in steps:
            try:
                r = run(cmd, cwd)
            except ToolMissing as e:
                print(f"{e} not found: install TeX Live (or MacTeX) to check compilation locally.", file=sys.stderr)
                return 2
            if r is None:
                timed_out = cmd
                break
        issues, pages = diagnose(cwd, main_rel.name, src_text)
        if timed_out:
            issues.append({"kind": "timeout", "detail": " ".join(timed_out), "fix": "It did not finish in 180 s; look for a loop or a prompt."})
        ok = is_ok(issues, pages)
        report = {"folder": str(folder), "main": main_tex, "pdf_pages": pages, "ok": ok, "issues": issues}
        if a.keep:
            report["build_dir"] = str(work)
        finished = True
    finally:
        if not a.keep:
            shutil.rmtree(tmp, ignore_errors=True)
        elif not finished and tmp.is_dir():
            print(f"build folder kept: {work if work.is_dir() else tmp}", file=sys.stderr)
    if a.json:
        print(json.dumps(report, indent=1))
    else:
        print(f"{main_tex}: {'compiles' if ok else 'does not compile cleanly'}" + (f", {pages} pages" if pages else ", no PDF"))
        for i in issues:
            print(f"- {i['kind']}: {i['detail']}\n  fix: {i['fix']}")
        if a.keep:
            print(f"build folder: {work}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
