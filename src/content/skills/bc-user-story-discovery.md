---
name: Business Central User Story Discovery
description: Turn workshop notes into a reviewable Business Central user story with testable acceptance criteria.
agentDescription: "Use this skill whenever the user wants to capture, draft or refine a Business Central functional requirement as a user story: workshop notes, a stakeholder request, or a one-line idea such as \"we want every sales invoice line to carry a department before posting\". Interviews the process owner, separates confirmed standard Business Central behavior from the customer's requested behavior, and returns a reviewable draft with testable acceptance criteria, exclusions, open questions and a pending approval status. Do not use for technical specifications, AL code, effort estimates or architecture decisions."
platforms: [Copilot Studio]
tags: [business-central, requirements, productivity]
author: Fernando Artigas Alfonso
authorUrl: "https://github.com/fernandoartalf"
authorGithub: fernandoartalf
version: 1.0.0
createdAt: 2026-11-04
updatedAt: 2026-11-04
bundle: bundles/bc-user-story-discovery.zip
licenseFile: LICENSE
---
Produce one reviewable Business Central user story per request, as Markdown in the conversation. Use `assets/user-story-template.md` as the skeleton. Work only from what the user supplies and from verifiable documentation. Never claim to have inspected a tenant, its setup or its data.

## 1. Intake

1. Read everything the user supplied (notes, transcript, request, pasted setup or screenshots) and extract: actor, pain, desired outcome, affected Business Central area, examples, scope, exceptions and exclusions.
2. Note which required items are still missing. Required: actor, desired capability, business value, pain points (at least two concrete ones), module or area, at least one real example, scope boundary, at least one exclusion, product owner or policy owner, preparer, and language of the deliverable (default to the language the user writes in).

## 2. Grouped interview

1. Ask for all missing items in a single grouped message of numbered questions, so the user answers once. Skip anything already answered. Do not draft before this round is answered, unless the user explicitly asks for a draft with gaps.
2. Ask a focused follow-up before continuing when an answer is vague or contradictory. Push back on:
   - A generic actor ("a user"): ask which role or permission set.
   - Subjective or unverifiable wording ("should", "might", "usually", "user-friendly", "appropriate", "as fast as possible"): rewrite it with the user into an objective statement.
   - An implicit threshold ("the amount is shown"): ask where, when and under which condition.
3. Never invent a product owner, preparer, policy owner or acceptance value. When the user cannot or will not name one, write `Not provided` and add an open question.

## 3. Blind-spot review

Before drafting, list the corner cases you detected as one grouped question. Offer three dispositions per item: **In scope** (becomes an acceptance criterion), **Out of scope** (goes to the exclusions) or **Unclear** (becomes an open question). Check each area below and raise at least one question per applicable area, skipping an area only when it plainly does not apply:

- Missing linked data (the referenced record does not exist yet).
- Deletion, blocking or deactivation of a referenced record.
- Duplicate or concurrent creation.
- Boundary values: blank, zero, maximum length, no attachment.
- Lifecycle: reopening, skipped states, partial processing.
- Permissions: a read-only user triggering a write path.
- Adjacent documents or flows the stakeholder may assume are covered (credit memos, returns, recurring or posted documents, bulk import, printing, notification).
- Conflict with planned future enhancements.

If the user gives no disposition for an item, record it as an open question. Do not drop it silently.

## 4. Separate fact, request and unknown

Build the "Current Situation" section from three explicitly labeled groups:

- **Confirmed standard behavior**: how standard Business Central works today, each fact naming the standard object, field, action or setup involved and its source. Verify with Microsoft Learn search and fetch tools when the host provides them.
- **Requested behavior**: the customer's policy or desired change, attributed to the person who stated it. This is a requirement, not a fact about the product.
- **Not verified**: any behavior you could not confirm. Mark it `Needs validation against the customer's Business Central version and setup` and add a matching open question.

When no documentation tool is available, put every product-behavior statement in the Not verified group and say that standard behavior could not be checked in this conversation. Do not present remembered behavior as confirmed. Describe the customer's tenant setup as fact only when the user pasted it, and then cite it as supplied by the user.

End the section with a **Conclusion** stating what standard behavior already covers (or, if unverified, what remains to be checked) and what gap the story closes. Where standard setup may already meet the need, name the option instead of assuming the gap.

## 5. Write the story

1. Fill the template. Keep the order: header, user story statement, business context, current situation, acceptance criteria, out of scope, open questions, approval.
2. Write at least three acceptance criteria, each with a short title and objective Given/When/Then bullets. Include at least one failure or rejection case and one valid case whenever the story enforces a rule. Each criterion must be testable by someone who has never seen the workshop.
3. Put every explicit exclusion in Out of Scope. Put every unresolved item in Open Questions, numbered, each with the person expected to answer it.
4. Set `status: draft` and leave `approved_date` empty. Do not mark the story approved: approval is recorded by a named approver outside this conversation.
5. Use `US-TBD` for the id unless the user supplies one. Do not allocate numbers.
6. Write in the language the user chose. Keep object, field and AL identifiers verbatim.
7. Do not number H2 headings manually and do not add source-id suffixes to headings.

## 6. Report

After the draft, list the open questions that need an answer and from whom, anything marked Not verified, and the items still blocking approval. Offer to revise. Create a file only if the user asks for one and a file tool exists. Otherwise deliver the Markdown in the conversation.

## Guardrails

- One story per request. If the input contains several independent requirements, ask which to write first.
- Do not produce technical design, object lists, effort or cost. Offer them as a separate next step.
- Do not recommend changing standard setup as a fix unless the user asked for options.
- Do not fabricate Microsoft Learn citations or version-specific behavior.
