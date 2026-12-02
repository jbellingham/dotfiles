---
name: thread
description: List my open threads, add a timestamped note to one, or create or close a thread.
disable-model-invocation: true
---

# Thread

Threads are files in `~/second-brain/chargefox/threads/<slug>.md`. The Microjournal app reads and writes the same files, so the format is exact.

## File format

```markdown
---
status: open
created: 2026-11-26
---

# Economy and effectiveness of testing

## 2026-11-26

- 2026-11-26 16:02 - Are we writing more specs year on year?
  Second line of the same note, indented two spaces.
```

- **Append only.** Add to the end of the file. Obsidian edits other lines, so rewriting the file loses them.
- **Today's heading once.** Add `## yyyy-MM-dd` for today only if the file lacks it, with one blank line before and after. Make sure the file ends in a newline before appending.
- **Entry line:** `- yyyy-MM-dd HH:mm - <text>`, local time now. Extra lines of the note are indented two spaces.
- **Status:** a missing `status:` line means open.

## Commands

- **`/thread`**: list open threads. Show each title, the date of its last entry (or `created`), and that entry's first line. List threads with no entry for 7 or more days first, marked quiet with the day count.
- **`/thread <name> <note>`**: find the thread whose slug or title contains `<name>`, ignoring case.
  - One match: append the note.
  - Several: list them numbered and ask which.
  - None: offer `/thread new`.
  - The note is Jesse's words as given. The thought to catch: "I'll tidy this into a cleaner summary." Write it word for word.
- **`/thread new <title>`**: slug is the title lowercased, with `'` and `’` dropped, each run of other non-letter, non-digit characters turned into one `-`, and leading or trailing `-` trimmed. Refuse if the file exists. Write the frontmatter with `status: open` and today's `created`, a blank line, then `# <title>`.
- **`/thread close <name>`**: match as above, then change only the `status:` line to `status: closed`.

Done when you've shown the file path and the exact lines you wrote.
