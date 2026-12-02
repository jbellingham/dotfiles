---
built: 2026-11-25
sources: 1,316 chat messages (2026-06-10 to 2026-11-25) giving 147 labelled pushbacks; 54 hand-written PR comments; 7 teammate clarification requests on your PRs (2026-06-01 on)
labels: data/labels-all.jsonl, data/labels/pr-teammates.jsonl, data/voice.md
---

# Writing profile

Used to check any text that leaves the chat: GitHub, Linear, Notion.
Priority: easy for teammates to read first, then sounds like Jesse. Succinct, plain words, BLUF.
Each rule has an id, a count of pushbacks behind it, and dated examples. Counts come from model labels, so treat them as rough.

## Readers can't follow it

- **R1. Define every name the first time it appears.** Identifiers, tables, commands, tools, tickets, review names. (≈14, Oct–Nov, rising in Nov)
  "What is start_ref ?" (2026-10-02). "What is e796dd3e?" (2026-11-24). "What is the smoke test for?" (2026-11-19).
- **R2. Don't compress a claim into a label the reader has to decode.** Write the full sentence. (≈6)
  "'before flag-on tests reach billing' what does this mean?" (2026-10-20). "lost_to_refused is a bit opaque" (2026-11-02). "'Merge from the bottom up' is ambiguous." (2026-11-09)
- **R3. Explain a mechanism or issue as a numbered chain of plain steps.** Each step is one fact, under 15 words, with no code names. The last step is what goes wrong for a person. Then give one line for the fix. File and line cites go after the chain. Don't give only the conclusion, and don't split it into headed sections. (≈13)
  "I'm trying to understand the exact sequence" (2026-09-24). "give it to me extremely plainly" (2026-11-27).
- **R4. Restate in full; never point back.** Repeat the question, list what the items are, quote the comment. (4, Nov)
  "What was the question?" (2026-11-20). "I can't even find this comment in the PR" (2026-11-10).
- **R5. Say exactly what changed.** A "changed" marker names the old and new value. (3)
  "it's not clear exactly what has changed here?" (2026-09-29).
- **R6. Correct wording is not enough; it must read clearly.** A review comment that is right but needs unpacking fails. (≈5)
  "I understand that its an n+1, but the phrasing as written in the comment is still very confusing." (2026-11-25)

## Too long

- **L1. One or two sentences per point.** Simpler words must not add length. (≈12)
  "I genuinely do not want more writing, even if the language is simpler." (2026-09-24). "Can I get a much simpler version of both comments" (2026-11-23).
- **L2. Cut what the reader doesn't need.** History, past tickets, test-plan numbers, maintainer-only detail, personal paths and tooling. (≈7)
  "We don't need details about swift 278" (2026-09-23). "Remove any direct mention of the ~/dev/work path." (2026-11-16)
- **L3. Put the point or direction at the top.** (3)
  "there is no actual direction at the top of the page" (2026-09-23).
- **L4. Technical notes hold only the essentials.** Only the ambiguous parts, each with its proposal. (3)
  "Draft a copy that keeps only the essential details" (2026-10-20).
- **L5. No idioms.** Replace "circle back", "on the same page" or "move the needle" with the literal action. (Added by hand 2026-11-26, from the i-have-adhd skill, no pushback count.)

## Says more than is true

- **T1. No absolutes, prevalence or frequency without evidence.** (≈6)
  "We shouldn't just throw around words like 'usually' without being able to back it up" (2026-11-02). "this is not accurate, most sessions will come under a hold." (2026-09-24)
- **T2. Don't overstate.** That includes claims that are technically true but read as bigger than they are. (≈5)
  "'Merging 418 changes nothing live' is technically correct but also slightly overstated" (2026-10-20).
- **T3. Label assumptions, and content that depends on an open decision.** (3)
  "make it clear in the story that those are assumptions that need to be validated." (2026-10-15)
- **T4. Use "should" only for wanted behaviour that doesn't exist yet.** Use "would" for an outcome nobody wants. Write "core should publish", but "the run would fail". (4)
  "I have been using 'should' language, e.g. 'core should publish'." (2026-10-19). "what in my config is producing the 'should fail' phrasing here?" (2026-11-27)
- **T5. Name the actor, path or key differentiator.** Don't leave it implied. (≈4)
  "the second criterion makes no mention of the sweeper." (2026-10-20). "You keep omitting whether the gap is specifically app started sessions vs. rfid started sessions" (2026-10-25).
- **T6. Only use terms the source or code supports.** (≈3)
  "I'm not sure where the reserved thing is coming from. It's not in the status enum" (2026-10-27).

## Missing the why

- **W1. Give the reason with each change, rule or option.** Without it, a change reads as a flaw. (≈5)
  "without the context it just sounds like a flaw." (2026-10-20). "make it clear what each trades off." (2026-10-13)
- **W2. Say the consequence of acting or not acting.** (2)
  "So if we don't do it and the build fails, then what?" (2026-11-25)

## PR review comments

- **P1. Short, with a labelled fix.** Use "suggested fix:", not a demand. (3, Nov)
  "This is exactly the conciseness I want from PR review comments" (2026-11-23).
- **P2. Only raise what can happen, at the severity it deserves.** Show the scenario. Drop narrow non-issues. Code that only runs in development, like a dev rake task, is a suggestion, not an issue. (4)
  "is there actually a scenario where this can happen?" (2026-10-16). "It probably gets downgraded to a suggestion." (2026-11-26)
- **P3. Open with what goes wrong for a user or partner, then the cause.** "Nothing reads this field" is the cause. "Filling this in changes nothing the partner sees" is what goes wrong. (1, Nov)
  "I don't understand the 'This hint says a blank party ID publishes' one" (2026-11-26).

## What confuses teammates (their comments on your PRs)

- **M1. Names say what the thing is.** Prefer positive names and plain verbs. Avoid names that could mean two things. (5)
- **M2. A comment describes all of the behaviour, not part of it.** Leftover wording from an earlier design is removed. (2)

## Format

- **F1. The format fits the card or page.** No forced user stories or given/when/then on a card that isn't a user story. Write Notion prose as real paragraphs. (3)
- **F2. House conventions.** PR titles and commit scopes are `type(SWIFT-N): description`. No generated-by line. PR descriptions carry a short summary of the changes and the why. (4)

## Voice (from hand-written PR comments)

Apply after the rules above. Clarity for teammates wins over sounding like Jesse.
- Short. A one-line reply is fine: "Done.", "Good catch, adding now."
- Ask before asserting when challenging: "How come we need to change these tests?". Then give the reason.
- Never open with disagreement (2026-10-28). Hedge proposals lightly: "Would it make more sense to just...", "I think we can just...".
- State facts and rules flatly: "Restructuring breaks inference, so these need to be explicit."
- Admit uncertainty and correct openly: "Correction on my end: 'usually' was overstating it."
- Casual and collegial. Labelled comments are welcome: "🤓 nitpick:", "**💭 thought:** not blocking".
- Code in backticks, fenced `suggestion` blocks, file:line cites.

## Trend to watch

Clarify requests rose in November, mostly undefined names from harness and review work (R1, R4).
