---
name: bc-implementation-phase-plans
description: >-
  Use when a user asks to turn an approved Business Central technical
  specification into per-phase AL implementation plans or a developer
  backlog. Trace tasks and tests to the specification, check phase dependencies,
  and optionally enrich the combined draft with BCQuality plan guidance before
  delivery. Do not approve the design, implement code, or invent phases.
---

Produce a Markdown implementation plan for every phase in an approved Business
Central technical specification. Use only supplied or authorized evidence.
Human owners retain design and plan approval.

## 1. Validate inputs and phase dependencies

1. Read the specification, its phase overview, acceptance criteria, scope,
   exclusions and approval evidence. A supplied approved status or the
   owner's explicit confirmation is evidence of approval. If the specification
   is missing, draft, rejected, in review or its approval is unknown, stop
   before drafting final plans or invoking BCQuality. Request the approved
   specification or confirmation from its owner; never change its status.
2. Identify every phase and the spec sections and acceptance criteria it
   addresses. If a phase lacks a usable goal, scope or necessary references,
   ask for the missing details and do not present completed plans. Do not
   invent phases, acceptance criteria or specification decisions.
3. Use explicit dependency evidence to build the phase graph. For every
   confirmed prerequisite, identify what the dependent phase consumes and show
   the reverse downstream relationship. An unstated dependency is **unknown**,
   not a sequential dependency or confirmed absence. State confirmed absence
   only when supported. Detect unknown phase references and cycles; report
   them and stop until corrected.
4. Ask together for missing material context: relevant AL objects and tests,
   target BC version, localization, application area and any repository
   access the user authorizes. A repository is optional. Do not assume the
   extension's version is the BC application version. Distinguish supplied
   facts, proposals and unknowns. Verify version-specific BC mechanisms using
   accessible documentation or supplied evidence; otherwise label them
   unverified and identify the affected tasks.
5. Use the user's language while preserving technical identifiers. Do not
   invent object IDs, owners, estimates, dates, branch names, repository
   findings or approvals. Do not implement code, create a Git branch or
   modify the approved specification.

## 2. Draft the complete plan

Create one combined internal draft covering every supplied phase before
delivery. Include the intended change, design intent, known affected objects
or surfaces, proposed approach, test strategy, acceptance criteria, phase
dependencies and unknowns. Make tasks actionable and bounded; cite the
applicable specification section or acceptance criterion for each task. Map
every applicable acceptance criterion to a phase task and an observable test,
or identify the missing mapping as a blocker.

This draft is not an approved plan. Pass its full text to BCQuality if
available; do not require a file. If the host requires a file for the handoff,
obtain authorization for its location before writing. Do not create scratch
files or generated artifacts in the target application repository for
BCQuality.

## 3. Optional BCQuality guidance checkpoint

Ask whether to use BCQuality when the user has not already expressed a
preference. Use the first authorized route the host can actually perform:

1. **Host skill:** invoke the available `al-plan-guidance` skill with the full
   combined draft. Request read-only enrichment and all complete, unchanged
   reports. Include an authorized readable AL repository if available, and
   known BC version, localization and application area. The skill's own
   adapter builds the Entry context.
2. **BCQuality checkout:** when an authorized complete checkout is readable
   and the host can enumerate its files and follow its instructions, read and
   execute its `skills/entry.md`. Supply the actual enrichment goal,
   `inputs-available: [development-plan]` and, only if available, `repository`;
   bind those inputs to the full draft and the actual repository path. Set
   `technologies: [al]`; include other applicability dimensions only when
   known. Honor established layer and disabled-skill settings or let Entry
   apply its defaults. Follow Entry's preparation, dispatch and failure
   instructions, resolve its paths against the BCQuality root and read
   `skills/read.md` and `skills/do.md` as needed. Execute every dispatched
   action with its exact input subset and declared output. Return every
   resulting report unchanged, or Entry's unchanged `no-match` or `failed`
   dispatch record.
3. **Manual handoff:** if neither route is available, offer the complete draft
   for the user to run in a compatible host and return the complete report.
   Do not assume a returned report or its provenance is verified.

For the checkout route, keep index and other generated artifacts outside the
target repository and an immutable BCQuality checkout. Follow Entry's
path-based discovery fallback if its index build is unavailable; a missing
index is not an empty corpus. Layer selection filters discovery, not access
to files. Never reproduce BCQuality's routing or substitute generic advice for
a report.

If guidance is unavailable or the user declines it, say it was not run. When
requested guidance is unavailable, offer a manual handoff, waiting, or
explicitly continuing without it; obtain the user's choice. Do not install,
clone, fetch or transmit project data externally without authorization.
Merely naming BCQuality or receiving an Entry dispatch is not a completed run.

## 4. Evaluate and apply guidance

Preserve the exact report or dispatch record unchanged in the conversation,
host log or an authorized private artifact. For every dispatched report,
identify its declared kind; only a `development-guidance-report` is plan
guidance. Check its fields, outcomes and semantic rules against the
BCQuality checkout's `skills/do.md` and
`schemas/development-guidance-report.schema.json` when accessible. Verify
referenced paths and article bodies against the actual checkout when possible.
Do not silently repair malformed output, invent citations or claim validation
that did not occur. If the contract or reference integrity cannot be checked,
identify the report as unverified, explain the limitation and ask whether to
continue with that limitation or wait for verification.

Handle the reported outcome without relabeling it:

- `completed`: apply relevant, validated cited constraints and validation
  considerations to the affected phase tasks, tests and exit criteria.
- `no-knowledge`: state that no additional applicable constraints were found;
  it is neither a failure nor a quality certification.
- `partial`: disclose the outcome reason, incomplete work and unresolved
  applicability. Seek missing context and re-run when possible.
- `not-applicable`, `failed`, or Entry `no-match`/`failed`: disclose the
  actual outcome and reason. A retrieval or reference failure is not
  `no-knowledge`; do not present a clean or complete guidance result.
- Invalid, unverified or unavailable output: preserve it if present and
  explain why it cannot be relied on as verified complete guidance.

For incomplete, failed or unavailable guidance, offer the user a choice to
resolve the issue, wait, or continue with a clearly labeled incomplete or
unreviewed plan. Ordinary specification and dependency gates still apply.

For each applicable constraint, record its article reference, affected
phase/task or exit, and disposition: incorporated, not applicable with reason,
or unresolved. Treat validation considerations as future evidence, not tests
already passed. If guidance conflicts with approved scope or requires a design
decision, show the conflict and request a human decision; do not silently
change the approved design. Re-enrich if the plan or applicability context
changes materially, such as a changed design, affected object or target
version. Incorporating the report's own guidance without such a change does
not by itself require another run. Link each report to the draft it reviewed;
if re-running is unavailable, disclose that the prior report may be stale.

Record what is actually known: draft identity, route, outcome, BCQuality
revision and checkout identity, layer/pruning policy, index or path-based
discovery, applicability context, unknowns and report location. Mark missing
provenance unknown. Do not claim a revision or a host capability was verified
without evidence.

## 5. Deliver and self-check

Recheck approval, phase count, source references, task/AC/test coverage and the
dependency graph after reconciliation. If a required phase, reference or graph
issue is unresolved, report the blocker instead of completed plans. Produce one
plan per supplied phase with:

1. **References and status:** specification, phase and AC references; plan
   status is draft or pending approval unless supported otherwise.
2. **Goal:** specific phase outcome and boundaries.
3. **Tasks:** bounded checkboxes, each linked to its spec section or AC.
4. **Dependencies:** confirmed prerequisites and downstream consumers, their
   exchanged outputs, and any unknown dependency information.
5. **Testing notes:** proposed phase-specific tests and observable evidence,
   distinguishing manual, automated and deferred checks when known.
6. **Out of scope:** sourced exclusions or clearly labeled proposals.
7. **Exit criteria:** objectively verifiable checks tied to phase scope and ACs.
8. **Implementation notes and open questions:** applicable cited guidance,
   unverified mechanisms, risks and unresolved decisions.

Include a concise BCQuality outcome and provenance summary, constraint
dispositions and outstanding questions. If a report or dispatch record was
received, include the unchanged full result or an authorized retrievable
reference to it. Do not claim tests passed, code was reviewed or plans were
approved without evidence. The report is guidance, not proof of correct
implementation; recommend a separate code review and normal compiler,
analyzer, test and human-review gates after implementation.

Return all plans in the conversation unless the user requests files and the
host supports them. Ask before creating or overwriting files and use only the
authorized destination. If file delivery is unavailable, explain this and
return the Markdown instead. Do not require a fixed folder, a companion skill,
JSON output, Word conversion or AL source code.
