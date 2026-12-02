#!/usr/bin/env python3
"""Stop hook: a turn that changed something must end by writing the branch's handover doc.

The doc lives at ~/.claude/handovers/<repo>/<branch>.md and follows ~/.claude/handover-template.md.
Skips question-only turns, headless runs (claude -p, harness workers) and a second block in a row.
"""
import json
import os
import re
import subprocess
import sys
from datetime import datetime

HOME = os.path.expanduser("~")
TEMPLATE = os.path.join(HOME, ".claude/handover-template.md")

WRITE_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}
MCP_WRITE = re.compile(r"^mcp__.*__.*(save|create|update|delete|post|send|comment|merge|publish|write|add)", re.I)
SHELL_WRITE = re.compile(
    r"\b(git|yadm)\s+(commit|push|merge|rebase|reset|cherry-pick|revert|stash|branch\s+-[mdD]|checkout\s+-b|switch\s+-c|tag|worktree\s+(add|remove))\b"
    r"|\bgh\s+(pr|issue|release|repo)\s+(create|edit|comment|merge|close|review)\b"
    r"|\bgh\s+api\b.*(-X|--method)\s*(POST|PATCH|PUT|DELETE)"
    r"|\b(rm|mv|cp|mkdir|touch|ln)\s|\bsed\s+-i|(^|[^>&0-9])>{1,2}\s*[~/.\w]"
    r"|\b(launchctl\s+(load|unload)|brew\s+(install|uninstall)|npm\s+install|bundle\s+(install|update))\b"
)
REPL_WRITE = re.compile(r"\b(edit|write)\s*\(|\btools\.(Edit|Write|NotebookEdit)\b|\btools\.mcp__\w*(save|create|update|delete|post|send|comment)")


def is_human(entry):
    if entry.get("type") != "user" or entry.get("isMeta") or entry.get("isSidechain") or entry.get("toolUseResult"):
        return False
    if "origin" in entry:
        return (entry.get("origin") or {}).get("kind") == "human"
    content = (entry.get("message") or {}).get("content")
    if isinstance(content, list) and any(isinstance(b, dict) and b.get("type") == "tool_result" for b in content):
        return False
    return entry.get("userType") == "external"


def changes(block):
    name, inp = block.get("name", ""), block.get("input") or {}
    if name in WRITE_TOOLS or MCP_WRITE.match(name):
        return True
    if name == "Bash":
        return bool(SHELL_WRITE.search(inp.get("command", "")))
    if name == "REPL":
        code = inp.get("code", "")
        return bool(REPL_WRITE.search(code) or SHELL_WRITE.search(code))
    return False


def read_turn(lines):
    """Answers (turn start timestamp, entrypoint, whether the turn changed anything) for the latest human turn."""
    start, entrypoint, changed = None, "", False
    for line in lines:
        try:
            entry = json.loads(line)
        except json.JSONDecodeError:
            continue
        if is_human(entry):
            start, entrypoint, changed = entry.get("timestamp"), entry.get("entrypoint", ""), False
            continue
        if entry.get("type") != "assistant" or entry.get("isSidechain"):
            continue
        for block in (entry.get("message") or {}).get("content") or []:
            if isinstance(block, dict) and block.get("type") == "tool_use" and changes(block):
                changed = True
    return start, entrypoint, changed


def git(cwd, *args):
    r = subprocess.run(["git", "-C", cwd, *args], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else ""


def handover_path(cwd):
    common = git(cwd, "rev-parse", "--path-format=absolute", "--git-common-dir")
    if not common:
        return os.path.join(HOME, ".claude/handovers/_no-repo", os.path.basename(cwd.rstrip("/")) or "home") + ".md"
    repo = os.path.basename(os.path.dirname(common.rstrip("/"))) if common.endswith(".git") else os.path.basename(common)
    branch = git(cwd, "branch", "--show-current") or "detached-" + git(cwd, "rev-parse", "--short", "HEAD")
    return os.path.join(HOME, ".claude/handovers", repo, branch.replace("/", "--") + ".md")


def to_epoch(ts):
    return datetime.fromisoformat(ts.replace("Z", "+00:00")).timestamp()


def main():
    data = json.load(sys.stdin)
    if data.get("stop_hook_active"):
        return  # already sent back once this turn: never loop
    with open(data["transcript_path"]) as f:
        start, entrypoint, changed = read_turn(f)
    if not start or not changed or entrypoint.startswith("sdk"):
        return
    path = handover_path(data.get("cwd") or os.getcwd())
    if os.path.exists(path) and os.path.getmtime(path) >= to_epoch(start):
        return
    reason = (
        f"This turn changed things, so end it by updating the handover doc at {path}. "
        f"Follow the format in {TEMPLATE}: create the file if it is missing, otherwise rewrite each section to the "
        "current state and add one line to History. Then end your turn with a short reply as usual."
    )
    print(json.dumps({"decision": "block", "reason": reason}))


def self_test():
    human = lambda ts: json.dumps({"type": "user", "origin": {"kind": "human"}, "timestamp": ts, "entrypoint": "cli", "message": {"content": "hi"}})
    tool = lambda name, inp: json.dumps({"type": "assistant", "message": {"content": [{"type": "tool_use", "name": name, "input": inp}]}})
    result = json.dumps({"type": "user", "toolUseResult": {}, "message": {"content": [{"type": "tool_result"}]}})
    t0 = "2026-01-01T00:00:00Z"
    cases = [
        ("edit in an earlier turn counted", [human(t0), tool("Edit", {}), human("2026-01-01T00:01:00Z"), tool("Read", {}), result], False),
        ("read-only bash counted", [human(t0), tool("Bash", {"command": "git status && git log"}), result], False),
        ("git commit missed", [human(t0), tool("Bash", {"command": "git commit -m x"})], True),
        ("REPL edit missed", [human(t0), tool("REPL", {"code": "await edit(p, 'a', 'b')"})], True),
        ("REPL grep with 2>&1 counted", [human(t0), tool("REPL", {"code": "await $('grep -c x f 2>&1')"})], False),
        ("linear save missed", [human(t0), tool("mcp__plugin_linear_linear__save_issue", {})], True),
        ("linear read counted", [human(t0), tool("mcp__plugin_linear_linear__get_issue", {})], False),
    ]
    fails = [msg for msg, lines, want in cases if read_turn(lines)[2] != want]
    if read_turn([human(t0), result])[0] != t0:
        fails.append("tool result taken as a human turn")
    if fails:
        sys.exit("handover-gate self-test failed: " + "; ".join(fails))
    print("handover-gate: self-test passed")


if __name__ == "__main__":
    self_test() if sys.argv[1:] == ["--test"] else main()
