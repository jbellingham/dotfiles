---
name: disambiguate
description: Ambiguity check on any written artefact that describes work to be done, before it is created or sent. Use when drafting or updating a Linear issue, ticket, todo, handover, spec or acceptance criteria.
---

# Disambiguate

A work artefact outlives the conversation that wrote it. The reader builds what the words say, not what we meant. Find every **fork** in the draft, close each one from a source, and ask the user about the rest. Run this before the artefact is created, so the user approves the final words once.

A **fork** is a phrase two competent engineers would build differently. Common shapes:

- A referent with no anchor: "the flow", "the old endpoint", "it", "the partner".
- Unbounded scope: "handle errors", "all sessions", "support roaming".
- No done line: nothing a reviewer could check to close the ticket.
- A soft quantity or time: "fast", "soon", "a few retries", "large accounts".
- Two words for one thing, or one word for two things.
- An unnamed system, team or owner.

## 1. Find the forks

Read the draft sentence by sentence. For each fork, write the two readings it allows. The thought to catch: "the meaning is obvious from our conversation". The reader was not in the conversation.

Done when every sentence has been read and each fork has two named readings.

## 2. Close forks from sources

Check sources cheapest first. Stop on a fork once one source states the answer.

1. This conversation.
2. The wiki: `~/wiki/vault/wiki/index.md`, then the pages it points to.
3. Code: CodeGraph where a `.codegraph/` exists, otherwise grep in the repo under `~/dev/work`.
4. Linear: `list_issues` by keyword for related and duplicate issues, then `list_comments` on the hits.
5. Notion: its search tool.

Send sweeps across many files or issues to a subagent with the list of forks. Read yourself only what you will quote.

A source closes a fork only when it states the answer. The thought to catch: "the code suggests reading A, so I'll pick A". Record that as a hint, and the fork stays open. Two sources that disagree also leave it open; carry both, with dates.

Done when every fork is either closed with a citation or marked open.

## 3. Report, then wait

Show the user, ranked by how far apart the two readings would build:

- **Rewrites** for closed forks: the old phrase, the new phrase, and the source (`file:line`, issue ID, wiki page or Notion URL).
- **Questions** for open forks: ask with `AskUserQuestion`, one question per fork, the two readings as options, and any hint in the option text.

Show at most 5 forks at a time. Hold the rest for the next round.

Rewrites need the user's OK as well as the answers. The thought to catch: "a source settled it, so I can apply it". Ask for one go-ahead on the whole list, and let the user cut items from it.

Create or update the artefact only after that go-ahead. Then apply the approved rewrites and answers word for word.

Done when every fork is rewritten, answered, or the user has said to leave it.
