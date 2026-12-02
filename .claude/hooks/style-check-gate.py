#!/usr/bin/env python3
"""PreToolUse gate: block text leaving the chat (GitHub, Linear, Notion) until style-checker has run this turn.

Like claim-check-gate.py, it proves the check ran after the user's latest prompt, not that it saw this exact text.
  python3 style-check-gate.py          reads the hook's JSON on stdin
  python3 style-check-gate.py --test   runs the self-test
"""
import json
import re
import sys
import tempfile

GH_MUTATIONS = (
    "addPullRequestReview", "addPullRequestReviewThread", "addPullRequestReviewThreadReply",
    "addPullRequestReviewComment", "updatePullRequestReviewComment", "updatePullRequestReview",
    "submitPullRequestReview", "addComment", "updateIssueComment", "createPullRequest", "updatePullRequest",
)
GH_CLI_POST = re.compile(r"\bgh\s+(pr|issue)\s+(comment|review|create)\b")
GH_CLI_EDIT = re.compile(r"\bgh\s+(pr|issue)\s+edit\b.*\s(-b|--body|--body-file|-t|--title)\b")
GH_API = re.compile(r"\bgh\s+api\b")
GH_REST_TEXT = re.compile(r"/(comments|reviews|pulls|issues)\b")
GH_REST_WRITE = re.compile(r"(-X|--method)\s*(POST|PATCH|PUT)|\s(-f|-F|--field|--raw-field|--input)\s")
LINEAR_ALWAYS = re.compile(r"^mcp__.*__(save_comment|save_diff_comment|save_document)$")
LINEAR_ISSUE = re.compile(r"^mcp__.*__save_issue$")
NOTION_ALWAYS = re.compile(r"^mcp__.*__notion-(create-pages|create-comment|update-comment)$")
NOTION_UPDATE = re.compile(r"^mcp__.*__notion-update-page$")

REASON = (
    "Not posted: style-checker has not run this turn. "
    "Launch the style-checker agent on the exact draft text and say where it is going. "
    "For an inline PR comment, also give the file, line and code it sits on. "
    "Apply every row from its checks 1 to 3, or turn one down and tell Jesse why in one line. "
    "Take voice rows where they don't cost clarity, then retry."
)


def is_post(tool_name, tool_input):
    if LINEAR_ALWAYS.match(tool_name) or NOTION_ALWAYS.match(tool_name):
        return True
    if LINEAR_ISSUE.match(tool_name):  # status or label changes carry no text
        return any(tool_input.get(k) for k in ("title", "description", "patch"))
    if NOTION_UPDATE.match(tool_name):
        return tool_input.get("command") != "update_properties"
    if tool_name != "Bash":
        return False
    cmd = tool_input.get("command", "")
    if GH_CLI_POST.search(cmd) or GH_CLI_EDIT.search(cmd):
        return True
    if not GH_API.search(cmd):
        return False
    if any(re.search(rf"\b{m}\b", cmd) for m in GH_MUTATIONS):
        return True
    return bool(GH_REST_TEXT.search(cmd) and GH_REST_WRITE.search(cmd))


def style_checker_ran_this_turn(transcript_path):
    ran = False
    with open(transcript_path, encoding="utf-8") as f:
        for line in f:
            try:
                entry = json.loads(line)
            except (json.JSONDecodeError, RecursionError):
                continue
            if entry.get("type") == "user" and (entry.get("origin") or {}).get("kind") == "human":
                ran = False
                continue
            if entry.get("type") != "assistant":
                continue
            for block in (entry.get("message") or {}).get("content") or []:
                if (
                    isinstance(block, dict)
                    and block.get("type") == "tool_use"
                    and block.get("name") in ("Agent", "Task")
                    and (block.get("input") or {}).get("subagent_type") == "style-checker"
                ):
                    ran = True
    return ran


def self_test():
    posts = [
        ("Bash", {"command": "gh pr comment 1 --body x"}),
        ("Bash", {"command": "gh pr create --title t --body b"}),
        ("Bash", {"command": "gh pr edit 1 --body b"}),
        ("Bash", {"command": "gh issue create -t t -b b"}),
        ("Bash", {"command": "gh api repos/o/r/pulls/1/comments -X POST -f body=x"}),
        ("Bash", {"command": "gh api graphql -f query='mutation { addPullRequestReview(input: {}) { x } }'"}),
        ("mcp__plugin_linear_linear__save_comment", {}),
        ("mcp__plugin_linear_linear__save_document", {}),
        ("mcp__plugin_linear_linear__save_issue", {"id": "S-1", "description": "d"}),
        ("mcp__claude_ai_Notion__notion-create-pages", {}),
        ("mcp__plugin_Notion_notion__notion-create-comment", {}),
        ("mcp__claude_ai_Notion__notion-update-page", {"command": "update_content"}),
    ]
    quiet = [
        ("Bash", {"command": "gh pr view 1 --comments"}),
        ("Bash", {"command": "gh pr edit 1 --add-label x"}),
        ("Bash", {"command": "gh api repos/o/r/pulls/1/comments"}),
        ("Bash", {"command": 'git commit -m "reply to review"'}),
        ("mcp__plugin_linear_linear__save_issue", {"id": "S-1", "state": "Done"}),
        ("mcp__plugin_linear_linear__get_issue", {}),
        ("mcp__claude_ai_Notion__notion-update-page", {"command": "update_properties"}),
        ("mcp__claude_ai_Notion__notion-fetch", {}),
    ]
    failures = [f"should gate: {p}" for p in posts if not is_post(*p)]
    failures += [f"should pass: {q}" for q in quiet if is_post(*q)]

    human = {"type": "user", "origin": {"kind": "human"}}
    def agent(t):
        return {"type": "assistant", "message": {"content": [
            {"type": "tool_use", "name": "Agent", "input": {"subagent_type": t}}]}}
    cases = {
        "checker after prompt": ([human, agent("style-checker")], True),
        "checker before prompt": ([agent("style-checker"), human], False),
        "claim-checker only": ([human, agent("claim-checker")], False),
        "no agent": ([human], False),
    }
    for label, (entries, expected) in cases.items():
        with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False) as f:
            f.write("\n".join(json.dumps(e) for e in entries) + "\nnot json\n")
        got = style_checker_ran_this_turn(f.name)
        if got != expected:
            failures.append(f"{label}: expected {expected}, got {got}")
    if failures:
        sys.exit("style-check-gate self-test failed:\n" + "\n".join(failures))
    print(f"style-check-gate: {len(posts)} gated, {len(quiet)} passed, {len(cases)} transcripts; all as expected")


def main():
    if sys.argv[1:] == ["--test"]:
        return self_test()
    try:
        payload = json.load(sys.stdin)
    except json.JSONDecodeError:
        return
    if not is_post(payload.get("tool_name", ""), payload.get("tool_input") or {}):
        return
    transcript_path = payload.get("transcript_path")
    if transcript_path and style_checker_ran_this_turn(transcript_path):
        return
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": REASON}}))


if __name__ == "__main__":
    main()
