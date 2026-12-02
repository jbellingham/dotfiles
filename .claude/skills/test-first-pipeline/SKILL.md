---
name: test-first-pipeline
description: "Run a Linear story test-first: failing specs from the ACs, your review, implement against frozen specs, then /pr-review."
disable-model-invocation: true
---

# Test-First Pipeline

The tests come from a different context than the code, so the implementer cannot bend them to fit. The specs pin
what the story's entry point does. The implementer owns everything behind it. You, the main session, own the brief,
the checks and every decision about whether a test is wrong. Subagents only write.

## 1. Read the story

Fetch the story and its comments with the Linear connector. List its acceptance criteria, numbered. If it has none,
stop and ask the user. Don't invent criteria.

Then hunt for ambiguity. An ambiguity is a point where two honest readings of the story make a spec assert different
things. Look for:

- a word that names more than one thing in the code, e.g. "session" or "cancelled".
- a case the criteria skip but the entry point must handle, e.g. a nil, a duplicate or a failing boundary.
- an amount, unit, rounding rule or time zone left unstated.
- two criteria that conflict, or a criterion with no testable outcome.
- a criterion that assumes the code does something it doesn't. Step 2's code read finds these.

If both readings give the same specs, it isn't an ambiguity. It's the implementer's call.

The thought to catch: "one reading is clearly what they meant". If you can name the other reading, list it. A wrong
guess here gets frozen into the specs.

## 2. Write the brief

Read the code the story touches. The brief holds:

- **Criteria.** The numbered list from step 1.
- **Entry point.** The public class, method signature and file path the story changes or adds. Usually one: a
  command, job, controller action or mutation. Name nothing behind it.
- **Boundaries.** What the entry point may reach that a spec stubs: HTTP, external APIs, other packs. Everything
  else runs for real.
- **New behaviour.** One bullet per thing the code must start doing, seen from the entry point. Tag each with the
  criterion it serves.
- **Kept behaviour.** One bullet per thing the change must not alter, seen from the entry point: logs, events,
  records written, calls across a boundary.
- **Specs a signature change breaks.** For each changed entry point signature, grep `spec/`, `engines/**/spec/` and
  `packs/**/spec/` for every stub or call. List each one.

The thought to catch: "naming the helper class saves the implementer a decision". It picks the seam before any code
exists, and a frozen spec then holds it there. Name the entry point, because callers depend on it. Leave the rest.

Write "does not" rules as kept bullets too, e.g. "a fresh claim never searches Pin". The old code's shape enforced
them. Once the implementer can reshape the code, only a spec does. The thought to catch: "I've listed every call it
makes".

**Ask before you dispatch.** With the brief drafted, ask the user about every ambiguity from steps 1 and 2. Use
AskUserQuestion, one question per ambiguity. Each question names the criterion and what each reading makes a spec
assert. Offer each reading as an option, your pick first. Write each answer into the brief as a criterion or bullet.
Step 3 waits until every ambiguity is answered. If you found none, say so in one line.

## 3. Test writer subagent

Dispatch with `model: opus`. Give it the brief only. Tell it to:

- Drive every example through the entry point. Stub only the brief's boundaries. Never stub or reference a class
  the brief doesn't name, because that pins the implementer's design.
- Map every brief bullet, new and kept, to an example. The map goes in the report. Names say the behaviour only:
  no criterion numbers or "(kept)" tags.
- One expectation per example where possible. No `:aggregate_failures` to bundle a result with its side effects.
- **New behaviour:** each example must fail on an **assertion**. A load error or NoMethodError is not red. An
  absence example ("claims nothing") passes on an empty skeleton. Prove it with a throwaway mutant that does the
  forbidden thing, then revert.
- **Kept behaviour:** point to an existing example that asserts it, or add one. These must pass now.
- Update every spec the brief lists as broken by a signature change.
- Create a skeleton for the entry point only (class, method signature, empty body) so specs load. Touch no
  production logic.
- Report: spec paths, a bullet → example map, and the run output.

Check the run yourself. A new-behaviour example that passes already tests existing behaviour or nothing, unless it
is an absence example the report proved with a mutant. When a
constructor changes, setup errors are expected, but only in the specs step 2 listed. Resolve anything else before
step 4.

## 4. Stop for the user

Show the bullet → example map and the spec diff. Ask the user to approve the tests. Apply their changes yourself or
through the test writer. Do not continue without approval.

On approval, commit the specs, the entry point skeleton and any `package_todo.yml` change (`test(<card-id>): ...`, e.g. `test(swift-386)`). Record the SHA. This is
the freeze point.

## 5. Implementer subagent

Dispatch with `model: opus`. Give it the brief, the spec paths and the freeze SHA. Tell it to:

- Make the specs pass with the smallest change that does it. Follow the rules files for the paths it edits.
  Add a parameter or inline the lines where they're needed. Don't introduce classes, value objects or extractions.
- Edit nothing under `spec/`, `engines/**/spec/` or `packs/**/spec/`.
- Stop and report if a spec is **wrong**: its expected value contradicts the ticket or domain. Say why.
- Stop and report if a spec **forces a worse design**: it is correct, but passing it needs code it would not
  otherwise write. Name the spec, the design it forces and the design it would choose. The thought to catch: "the
  spec is right, so I'll make the code fit".
- Stop at green. Don't refactor. Run `bundle exec rubocop -a` on changed files. Where an offence remains because of
  the minimal change (`Metrics/ParameterLists`, `AbcSize`, `CyclomaticComplexity`), add a targeted inline
  `rubocop:disable` with a reason (`-- minimal change, cleanup stacked`) rather than reshaping the code. The thought to catch: "a value object would avoid the disable".
- List proposed cleanups: what would change, why, and which disable it removes. Include any spec change a cleanup
  needs. Make none of them.
- A cleanup that reshapes what the feature consumes (new arguments threaded through existing calls) goes below the
  feature in the stack, not above it. Flag it as "goes first". The thought to catch: "group them in a later PR".
- Report the spec run output.

## 6. Verify

Do these yourself. The implementer's report is a claim, not proof.

1. `git diff --name-only <latest-freeze-sha> -- spec engines/*/spec packs/*/spec` prints nothing. If it does, reject
   the run.
2. Run the spec files from step 3. All green, including the setup-error specs from step 2.
3. Run the spec files for every production file the implementer changed.
4. Run `bundle exec packwerk check`.
5. List any spec touching the changed files that a tag excludes (such as `:pin_api`). Report it. Don't skip it silently.

If the implementer reported a wrong spec, judge it by where the new expected value comes from. From the ticket, domain
or a wrong factory: fix the spec, re-commit, re-show the user. From the failure output: the spec stands. Send the
implementer back.

If the implementer reported a spec that forces a worse design, or proposed a seam-only change, check every assertion
survives: same inputs at the entry point, same expected values, same observable effects. If one changes, it is not a
seam change. Judge it as a wrong spec. If all survive, show the user the spec diff and the design it unlocks. On
approval, apply it, commit it as a new freeze and send the implementer back.

## 7. Review

Dispatch a reviewer with `model: opus`. Tell it to run the `pr-review` skill on the branch against `master` and return
its findings. Send correctness findings straight to the implementer, under the same rules as step 5. A finding that
needs a spec change comes to you. Judge it as in step 6, then take it to the user. Add design and tidy findings to the
cleanup list instead. Run step 6 again. One review round only.

## 8. Hand back

Report what passed, what you checked, the review findings and what the implementer did with each. List anything
unresolved. Then list the cleanup proposals: each inline `rubocop:disable` and what would remove it, plus the
implementer's and reviewer's design and tidy findings. The user picks which become follow-up PRs in the stack. Each
runs through this pipeline as its own change. Don't open a PR. The user does a final pass.

## Headless, inside the harness

When the arguments say "Run headless inside the harness", no person is in the session. The harness unit is named
in the arguments; its folder is `<harness>/units/<unit>/`.

- Step 1: the card is at the end of the unit's brief.md. Don't fetch it from Linear.
- Write the step 2 brief to the unit's plan.md. It replaces the conversation, so a fresh session can resume from it.
- Every stop for the user becomes a file, then you stop. Write the unit's ask.md with a `## Questions` section and an
  empty `## Answers` heading below it. Step 2: number each ambiguity and name each reading, as the question would.
  Step 4: the bullet → example map, the spec paths and how to see the diff (`git diff` in the workspace).
  Update handover.md with the step you stopped at. Commit nothing that waits on the answer.
- On resume, the answers are in the unit's `asks/` folder. Read plan.md and handover.md, then go on from the step
  after the stop. Treat each answer as the step's user answer.
- Steps 3, 5 and 7: run the subagents as written. Step 8's report goes in handover.md. Fill in pr.md, commit, and
  stop. Don't open a PR.

## Where you'll defect

| The thought | The correction |
|---|---|
| "I'll take the likely reading and flag it at the review stop" | Step 4 reviews tests, not intent. A reading spread across twenty examples is hard to spot there. Ask in step 2. |
| "The implementer says green" | Run it. Step 6 exists because reports drop detail. |
| "It's a one-line spec fix, I'll make it during implementation" | The specs are frozen. Go back to step 4 with the user. |
| "Small story, the review stop is overkill" | The tests are what every later step trusts. The stop is the cheapest place to catch a wrong one. |
| "I'll pass the implementer the test writer's reasoning" | Give it the brief and specs only. Shared reasoning is how one agent's wrong assumption reaches both. |
| "The existing specs already guard kept behaviour" | Check that an example asserts each kept bullet. The trial's existing specs never asserted the placed log. |
| "Green, but the shape is ugly, I'll let it reshape" | The first PR is the minimal change. Ugly shape becomes a cleanup proposal, and a disable marks where. |
| "The design finding needs a spec change, so it can wait" | It goes on the cleanup list. Dropping it is how the pipeline ships worse code than a solo run. |
