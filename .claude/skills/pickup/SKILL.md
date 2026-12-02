---
name: pickup
description: Lists the handover docs in ~/.claude/handovers, asks Jesse which piece of work to continue, then resumes it. Use for /pickup.
disable-model-invocation: true
---

# Pick up handed-over work

Handover docs live at `~/.claude/handovers/<repo>/<branch>.md`. Their format is in `~/.claude/handover-template.md`. The `Status`, `Updated`, `Path` and `Next` header lines are what this skill reads.

## 1. List the open work

Run:

```sh
grep -H -m4 -E '^(Status|Updated|Path|Next):' ~/.claude/handovers/*/*.md
```

Group the lines by file. A doc whose Status starts with `done` is finished. Count those, and leave them out of the choice. Sort the rest by `Updated`, newest first.

Done when every doc is either in the open list or in the done count. If there are no open docs, say so and stop.

## 2. Ask which to continue

Ask with AskUserQuestion. Each option is one doc:
- label: `<repo> / <branch>`
- description: its Status line, then its Next line

AskUserQuestion holds 4 options. With more than 4 open docs, offer the 4 newest, then list the rest in the question text as `<repo> / <branch>: <Next>`, so Jesse can name one through Other. End the question with the done count, for example "3 more are done".

## 3. Check the doc against reality

Read the whole chosen doc. Then check its `To continue > State` section at its `Path`. Look at the branch, the unpushed commits, the uncommitted files and the PR's state and checks.

The thought to catch: "the doc says the next step is X, so I'll start X." The doc is a snapshot. A teammate may have merged the PR, or Jesse may have finished the step by hand. Report each State claim as still true or changed.

Done when every State claim is marked still true or changed.

## 4. Resume

Tell Jesse in a few lines:
- what the work is, from `At a glance`
- what changed since the doc was written, from step 3
- the next action, and anything listed under `Waiting on Jesse`

Path differs from this session's working directory: say so. Offer to work with absolute paths here, or to have Jesse start a new session in that Path.

When `Waiting on Jesse` has items, ask those first. Otherwise start the next action.
