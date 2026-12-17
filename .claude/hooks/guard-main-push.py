#!/usr/bin/env python3
"""PreToolUse hook: any `git push` that may update main/master requires explicit human approval.

Returns permissionDecision "ask", so Claude Code shows a confirmation prompt to the human
(even in auto-accept modes) instead of running the push silently.
"""
import json, re, subprocess, sys

data = json.load(sys.stdin)
cmd = (data.get("tool_input") or {}).get("command", "")

# Split compound commands and look at each git push segment.
for seg in re.split(r"&&|\|\||;|\n|\|", cmd):
    seg = seg.strip()
    if not re.search(r"\bgit\b(\s+-\S+(\s+\S+)?)*\s+push\b", seg):
        continue
    protected = re.compile(r"(^|[\s:/+])(main|master)(\s|$)")
    explicit_ref = protected.search(seg)
    try:
        branch = subprocess.run(["git", "branch", "--show-current"],
                                capture_output=True, text=True, cwd=data.get("cwd")).stdout.strip()
    except Exception:
        branch = ""
    # No explicit refspec -> pushes current branch; --all/--mirror touch everything.
    args = [a for a in seg.split() if not a.startswith("-")][2:]
    implicit_on_main = len(args) < 2 and branch in ("main", "master")
    wide = re.search(r"--(all|mirror)\b", seg)
    if explicit_ref or implicit_on_main or wide:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "ask",
            "permissionDecisionReason":
                "Push to main requires explicit human approval. Approve only if you asked for this push."}}))
        sys.exit(0)
sys.exit(0)
