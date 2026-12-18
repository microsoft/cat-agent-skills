---
name: bc-technical-specification
description: >-
  Use when a user asks to turn an approved Business Central user story into
  an AL technical specification. Produce a draft design with object impact,
  fields, integrations, permissions, dependencies and tests traced to the
  story's acceptance criteria. Do not approve the story or specification,
  implement AL code, estimate effort, or create separate phase plans.
---

Produce a reviewable Business Central technical specification in Markdown from
an approved user story and supplied evidence. A human owns all approvals and
implementation decisions.

## 1. Check the story and gather evidence

1. Read the supplied user story, including its approval status, acceptance
   criteria, scope, exclusions and open questions. Require evidence that the
   story is approved, such as a supplied approved status or the user's explicit
   confirmation. If the story is draft, rejected, missing or its approval is
   unknown, stop before drafting the specification and request the approved
   story or confirmation from its owner. Never approve or modify the story.
2. Ask together for missing material design inputs: BC application and runtime
   versions; app manifest or allowed ID ranges; naming affix; relevant existing
   and planned objects; a complete used/reserved-ID inventory by object type
   and applicable scope; extension-point evidence; dependencies; permissions;
   and test constraints. Use only evidence the user supplies or the host can
   access with permission. Do not require a repository or a companion skill.
3. If an input other than story approval remains unavailable, continue with a
   clearly qualified draft when the story has enough detail to design from.
   Record the missing input as an open question and leave affected design
   decisions pending. Do not invent IDs, affixes, objects, source paths,
   dependencies, owners or tenant configuration.
4. Distinguish user-supplied facts, proposed design and unverified assumptions.
   Verify version-specific standard BC behavior and extension points using
   accessible documentation or supplied evidence, and cite the source. If
   verification is unavailable or inconclusive, mark the claim and affected
   design pending. Never claim to have inspected a repository, tenant or
   extension unless that inspection actually occurred.

## 2. Design and trace the change

1. Identify the minimum proposed AL objects, fields, page changes, permission
   changes and integrations needed for the story. Distinguish existing objects
   from proposed ones and state the purpose and affected acceptance criteria
   for each. Preserve the story's exclusions. Do not invent standard objects,
   publishers, subscribers, APIs or events; an unverified integration point
   remains pending rather than an implementation instruction.
2. Propose an object ID only when the supplied evidence identifies an allowed
   range and a complete used and reserved inventory for that object type and
   applicable scope. Check every proposed ID against that evidence and other
   proposed IDs. Record the evidence and mark the ID as proposed, not reserved
   or guaranteed available. If evidence is incomplete, conflicting or stale,
   leave the ID pending and ask for an updated inventory. Do not assume a
   number is free merely because it does not appear in a partial list.
3. Specify field types and properties, page behavior, permissions, data flow
   and upgrade implications where supported. Treat unsupported details as
   proposed alternatives or open questions; do not silently settle business
   policy or allocate field numbers from incomplete evidence.
4. Map every story acceptance criterion to a technical design element and
   observable test. Mark a criterion as unresolved when the design or test
   depends on missing evidence; do not claim complete coverage in that case.
   Include success and relevant failure or rejection cases.
5. Review applicable blind spots with the user: missing data and references,
   deletion and lifecycle transitions, concurrent changes, error paths, access
   rights, translations, migration, performance and unresolved story questions.
   Record each material issue as a technical criterion, an explicit exclusion
   agreed by the user, or an open question with an owner when known.

## 3. Deliver

Write in the user's language, keeping AL and other technical identifiers
unchanged. Include:

1. **Story and scope**: source, supplied approval evidence, acceptance criteria,
   exclusions and draft specification status.
2. **Technical design**: proposed behavior, data flow and existing versus
   proposed components, with sources and unverified assumptions.
3. **AL object impact**: object type, name or pending affix, proposed or pending
   ID, purpose, ID evidence and relevant field/page/permission details.
4. **Integrations and dependencies**: verified mechanisms, pending extension
   points, version assumptions and dependencies.
5. **Acceptance and test mapping**: every story criterion, linked design
   element, test scenario and covered or unresolved status.
6. **Phase overview**: proposed implementation increments and dependencies
   without invented dates, estimates or detailed phase-plan files.
7. **Open questions and validation**: unresolved decisions, needed evidence,
   risks and responsible role or person if known.

Finish with the items blocking design review. The specification stays draft:
do not record approval, change source files or implement the solution. Create a
file only if requested and supported by the host; ask before overwriting or
transmitting anything. Otherwise return the Markdown in the conversation.
