#!/usr/bin/env python3
"""Check a claims ledger before anything in it is reported.

Usage:
    python3 check_ledger.py claims_ledger.yaml            # structure and files
    python3 check_ledger.py claims_ledger.yaml --release  # also require audit: pass
    python3 check_ledger.py --self-test

Exit code 0 means every entry passed. Exit code 1 lists what is missing. The
write-up step runs this with --release and stops on a non-zero exit.

The ledger is a YAML list. One entry per statement that may be reported.
See references/records.md for the fields.
"""
import os
import sys

TYPES = {"value", "bound", "change_in_time", "geometric_match", "budget", "resolution"}
GRADES = {"computed", "inferred", "assumed"}
AUDITS = {"pending", "pass", "reword", "fail"}
REQUIRED = ("id", "statement", "type", "grade", "verified", "audit")
# Needed whenever the statement rests on a calculation.
COMPUTED = ("step", "output", "uncertainty_from")
# Extra fields by claim type. Each one is a test the study skipped at least once.
BY_TYPE = {
    "bound": ("inequality",),
    "change_in_time": ("counter_prediction", "counter_test", "residual_confound"),
    "geometric_match": ("geometry", "chance_share"),
    "budget": ("required", "supplied"),
    "resolution": ("recovery_test",),
}
FILE_FIELDS = ("output", "validation", "counter_test", "geometry", "recovery_test")


def blank(v):
    return v is None or (isinstance(v, str) and (not v.strip() or v.strip().startswith("<")))


def check_entry(e, root, release):
    problems = []
    for f in REQUIRED:
        if blank(e.get(f)):
            problems.append(f"missing {f}")
    t, g, a = e.get("type"), e.get("grade"), e.get("audit")
    if t is not None and t not in TYPES:
        problems.append(f"type '{t}' is not one of {sorted(TYPES)}")
    if g is not None and g not in GRADES:
        problems.append(f"grade '{g}' is not one of {sorted(GRADES)}")
    if a is not None and a not in AUDITS:
        problems.append(f"audit '{a}' is not one of {sorted(AUDITS)}")
    if g == "computed":
        for f in COMPUTED:
            if blank(e.get(f)):
                problems.append(f"computed claim missing {f}")
        if blank(e.get("validation")) and not e.get("no_kernel"):
            problems.append("computed claim missing validation (set no_kernel: true if the "
                            "number involves no kernel, estimator or solver)")
    for f in BY_TYPE.get(t, ()):
        if blank(e.get(f)):
            problems.append(f"{t} claim missing {f}")
    v = str(e.get("verified", ""))
    if v and not (v.startswith("rerun") or v.startswith("read")):
        problems.append("verified must start with 'rerun <date>' or 'read from record'")
    for f in FILE_FIELDS:
        val = e.get(f)
        if blank(val) or not isinstance(val, str):
            continue
        path = val.split("#", 1)[0]
        if "://" in path:
            continue
        if not os.path.exists(os.path.join(root, path)):
            problems.append(f"{f}: file not found: {path}")
    if release and a != "pass":
        problems.append(f"not released: audit is '{a}'")
    return problems


def check(entries, root, release):
    report, seen = [], set()
    if not isinstance(entries, list):
        return ["the ledger must be a YAML list of entries"]
    for i, e in enumerate(entries):
        if not isinstance(e, dict):
            report.append(f"entry {i}: not a mapping")
            continue
        name = e.get("id", f"entry {i}")
        if name in seen:
            report.append(f"{name}: duplicate id")
        seen.add(name)
        report += [f"{name}: {p}" for p in check_entry(e, root, release)]
    return report


def self_test():
    good = {"id": "a", "statement": "x is 1.5 +/- 0.1", "type": "value", "grade": "computed",
            "verified": "rerun 2026-01-01", "audit": "pass", "step": "s", "output": "o.json#k",
            "uncertainty_from": "end-to-end synthetic", "no_kernel": True}
    cases = [
        ("complete value claim", [good], True, 1),            # o.json does not exist
        ("bound without inequality",
         [dict(good, type="bound", output="http://x/o.json")], False, 1),
        ("change in time without counter test",
         [dict(good, type="change_in_time", output="http://x/o.json")], False, 3),
        ("assumed claim needs no output",
         [{"id": "b", "statement": "seal assumed", "type": "value", "grade": "assumed",
           "verified": "read from record", "audit": "pending"}], False, 0),
        ("release refuses pending",
         [{"id": "b", "statement": "seal assumed", "type": "value", "grade": "assumed",
           "verified": "read from record", "audit": "pending"}], True, 1),
        ("placeholder counts as blank",
         [dict(good, output="<path>#<key>")], False, 1),
    ]
    failed = 0
    for name, entries, release, expected in cases:
        n = len(check(entries, "/nonexistent-root", release))
        ok = n == expected
        failed += not ok
        print(("ok   " if ok else "FAIL ") + f"{name}: {n} problems, expected {expected}")
    print(f"{len(cases) - failed} of {len(cases)} passed")
    return 1 if failed else 0


def main(argv):
    if "--self-test" in argv:
        return self_test()
    args = [a for a in argv[1:] if not a.startswith("--")]
    if not args:
        print(__doc__)
        return 1
    try:
        import yaml
    except ImportError:
        print("PyYAML is needed: install pyyaml in the study environment.")
        return 1
    path = args[0]
    with open(path) as f:
        entries = yaml.safe_load(f) or []
    report = check(entries, os.path.dirname(os.path.abspath(path)), "--release" in argv)
    for line in report:
        print(line)
    n = len(entries) if isinstance(entries, list) else 0
    print(f"{n} entries, {len(report)} problems")
    return 1 if report else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
