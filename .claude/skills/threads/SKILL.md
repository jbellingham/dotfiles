---
name: threads
description: Scan recent chat sessions, GitHub and Linear for news on my threads, and suggest entries and new threads.
disable-model-invocation: true
---

# Threads scan

Suggests entries for existing threads, and new threads, from recent activity. **It writes nothing until Jesse picks.** Thread files and their format are in `~/.claude/skills/thread/SKILL.md`. Read it before step 1.

## 1. Window

An argument like `3d` means the last 3 days, counting today. No argument means today.

## 2. Read the threads

For each open thread in `~/second-brain/chargefox/threads/`, note the title, slug and its last 5 entries. Those entries are what's already recorded.

## 3. Gather

Send each source to its own Haiku subagent, all at once. Each returns items as `date | source | what happened, in one line | link`, and nothing else.

- **Chat**: `today-<date>.md` and `today-<date>.done.md` for each date in the window, in every `~/dev/*/.remember/` and `~/dev/work/*/.remember/`. Add `now.md` from each when the window includes today and the file was last modified inside the window. Its entries carry a time but no date, so a stale one reads as today's work. One item per piece of work, not per session.
- **GitHub**: `gh search prs` with `--author @me`, then `--reviewed-by @me`, then `--commenter @me`, each with `--updated ">=<first date>"`. One item per PR, saying what Jesse did on it.
- **Linear**: `mcp__plugin_linear_linear__list_issues` with assignee "me" and `updatedAt` "-P<n>D". One item per issue, saying what changed. Comments on issues assigned to others are out of reach. Say so in the report.

A source that fails is named in the report. The scan still runs on the rest.

## 4. Match

- Give each item at most one thread, by meaning. Use the thread's title and recent entries, not just keywords.
- Drop an item a recent entry already covers: the same link, or the same fact.
- The thought to catch: "this is loosely related, I'll add it." Keep an item only if Jesse would want it when picking that thread back up after a week.
- Items that fit no thread: group them by piece of work. A group with 2 or more items, or one item that clearly starts ongoing work, becomes a new-thread suggestion. Count the rest.

## 5. Suggest

Show at most 10 suggestions, numbered: entries for existing threads first, then new threads. Each shows the exact entry text it would write: one or two short sentences, then the links. One entry per thread.

```
1. Pre-auth for roaming milestone lead
   Reviewed #8462, hold linking. SWIFT-472 moved to In Review.
   https://github.com/... https://linear.app/...
2. New thread: Stuck ACTIVE sessions
   Traced repeated PENDING to ACTIVE flips to FetchSessionsJob. Root cause unverified.
   https://...
```

End with the count of items that fit nothing, any failed source, and: "Pick numbers, all, or none. Edit any text first if you like."

## 6. Write

Wait for Jesse's pick. Write each chosen entry with the format in `/thread`: a new thread is created first, then gets its entry. Use the text as shown, or as Jesse edited it.

Done when every picked suggestion is written and you've listed each file path with the lines added.
