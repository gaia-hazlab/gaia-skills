#!/usr/bin/env python3
"""Tool-call guard for sequence-analysis studies.

Optional. A person may wire it up as a PreToolUse hook in Claude Code or OpenAI
Codex; the skill does not install it and an agent should not. Both clients send
one JSON object on stdin with `tool_name` and `tool_input`. Exit code 2 with a
reason on stderr blocks the call; exit code 0 lets it through. It reads stdin
only, writes nothing and uses no network.

The rules are ones that a written instruction failed to hold in practice. Set
SWARM_GUARD=off to disable the guard for one session.

Test it without an agent:
    python3 guard.py --self-test
"""
import json
import os
import re
import sys

# Folders whose files only a script may write. A number is reportable only if a
# script in the study runner produced it.
SCRIPT_ONLY_DIRS = ("outputs",)

# Built documents. Edit the generator, never the export.
EXPORT_SUFFIXES = (".docx", ".pdf")
EXPORT_DIRS = ("paper",)

BASH_RULES = [
    (r"\bgit\s+(?:-C\s+\S+\s+)?push\b",
     "git push is released by the scientist, not by an agent. Stop and ask."),
    (r"\bgit\s+(?:-C\s+\S+\s+)?stash\b",
     "git stash is not used in a study repository: it hides outputs that later steps read."),
    (r"\bactive\s+document\b",
     "Address a document by name. 'active document' may be a file the user has open."),
    (r"\bfront\s+document\b",
     "Address a document by name. 'front document' may be a file the user has open."),
]


def parts(path):
    return [p for p in re.split(r"[\\/]+", path) if p]


def check_write(path):
    # Case-insensitive: Outputs/ and PAPER/ are the same folders on macOS and Windows.
    p = [x.lower() for x in parts(path)]
    for d in SCRIPT_ONLY_DIRS:
        if d in p[:-1]:
            return (f"{path}: files under {d}/ are written by study scripts only. "
                    "Change the script and rerun the step.")
    if path.lower().endswith(EXPORT_SUFFIXES) and any(d in p[:-1] for d in EXPORT_DIRS):
        return f"{path}: this is a built document. Edit its generator and rebuild."
    return None


def check_bash(command):
    for pattern, reason in BASH_RULES:
        if re.search(pattern, command, flags=re.IGNORECASE):
            return reason
    return None


def decide(event):
    tool = str(event.get("tool_name", ""))
    args = event.get("tool_input") or {}
    if not isinstance(args, dict):
        return None
    if tool.lower() in ("bash", "shell", "local_shell", "exec_command"):
        command = args.get("command") or args.get("cmd") or ""
        if isinstance(command, list):
            command = " ".join(str(c) for c in command)
        return check_bash(str(command))
    if tool.lower() in ("edit", "write", "multiedit", "notebookedit", "apply_patch"):
        path = args.get("file_path") or args.get("path") or args.get("notebook_path") or ""
        if path:
            return check_write(str(path))
        patch = args.get("input") or args.get("patch") or ""
        for m in re.finditer(r"^\*\*\* (?:Add|Update|Delete) File: (.+)$", str(patch), flags=re.M):
            reason = check_write(m.group(1).strip())
            if reason:
                return reason
    return None


def self_test():
    cases = [
        ({"tool_name": "Bash", "tool_input": {"command": "git push origin main"}}, True),
        ({"tool_name": "Bash", "tool_input": {"command": "git -C /repo push"}}, True),
        ({"tool_name": "Bash", "tool_input": {"command": "git status"}}, False),
        ({"tool_name": "Bash", "tool_input": {"command": "git stash"}}, True),
        ({"tool_name": "Bash",
          "tool_input": {"command": "osascript -e 'set d to active document'"}}, True),
        ({"tool_name": "Bash", "tool_input": {"command": "python run_study.py --only x"}}, False),
        ({"tool_name": "Write", "tool_input": {"file_path": "/s/outputs/a.json"}}, True),
        ({"tool_name": "Edit", "tool_input": {"file_path": "/s/source/outputs_reader.py"}}, False),
        ({"tool_name": "Write", "tool_input": {"file_path": "/s/paper/Supp.docx"}}, True),
        ({"tool_name": "Write", "tool_input": {"file_path": "/s/paper/build_supp.js"}}, False),
        ({"tool_name": "Write", "tool_input": {"file_path": "/s/Outputs/a.json"}}, True),
        ({"tool_name": "Write", "tool_input": {"file_path": "/s/PAPER/Supp.PDF"}}, True),
        ({"tool_name": "apply_patch",
          "tool_input": {"input": "*** Begin Patch\n*** Update File: outputs/x.csv\n"}}, True),
        ({"tool_name": "Read", "tool_input": {"file_path": "/s/outputs/a.json"}}, False),
    ]
    failed = 0
    for event, should_block in cases:
        blocked = decide(event) is not None
        ok = blocked == should_block
        failed += not ok
        print(("ok   " if ok else "FAIL ") + json.dumps(event)[:90])
    print(f"{len(cases) - failed} of {len(cases)} passed")
    return 1 if failed else 0


def main():
    if "--self-test" in sys.argv:
        return self_test()
    if os.environ.get("SWARM_GUARD", "").lower() == "off":
        return 0
    try:
        event = json.load(sys.stdin)
    except Exception:
        return 0  # never block on a malformed event
    reason = decide(event)
    if reason:
        print("Blocked by the sequence-analysis guard: " + reason, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
