---
name: bc-architecture-decisions
description: >-
  Use when a user asks to document or compare architecture decisions for a
  Business Central change, integration or technical design. Turn a supplied
  design brief, specification or requirements into a draft architecture
  document with traceable drivers, alternatives, decision records, runtime
  flows, data ownership and cross-cutting concerns. Do not implement the
  solution, estimate effort or claim the architecture is approved.
---

Produce a reviewable Business Central architecture document in Markdown. Explain
why the proposed design fits the supplied requirements; a human architect owns
the final decisions and approval.

## 1. Gather and qualify evidence

1. Read the supplied design brief or technical specification, requirements,
   acceptance criteria, landscape, scope, exclusions and constraints. Record
   each source and its review or approval status as supplied. If no design
   brief or requirements are available, ask for them before drafting.
2. Ask together for missing material inputs: the affected BC version and
   deployment model; existing components and integration boundaries; data
   ownership and flows; security, performance and reliability requirements;
   operational responsibilities; and relevant open decisions. Do not require
   a repository, another skill or access to a tenant.
3. If a spec is draft, unreviewed or has unresolved questions, say that the
   architecture is provisional. If information remains unavailable, continue
   with an explicitly qualified draft when the user has supplied enough
   context; list the gaps and their decision owners if known. Do not invent
   tenant settings, component capabilities, existing objects or approvals.
4. Separate supplied facts, verified product behavior, proposed decisions and
   unverified assumptions. When an accessible documentation tool is available,
   verify relevant BC mechanisms against the stated version and cite the
   source. Otherwise mark each affected claim as unverified and identify the
   validation needed. Never claim to have inspected a repository, service or
   tenant unless that inspection actually occurred.

## 2. Derive and review the architecture

1. Turn the supplied requirements and acceptance criteria into architectural
   drivers, each with a source. Identify the components and responsibilities
   needed for the proposed solution; label proposed components separately from
   existing ones. Do not present an unverified legacy component as unchanged.
2. For each material decision, compare at least two credible alternatives
   including the proposed option. Record the context and linked drivers, the
   proposed decision, trade-offs and consequences, and why the other option
   was not chosen. If decisive evidence is missing, mark the decision pending
   or conditional and explain what would change it.
3. Trace every driver to a decision or explicitly flag it as uncovered. Each
   decision must cite at least one driver. Do not invent extra requirements or
   decisions merely to fill the document.
4. Review relevant blind spots: error handling, duplicate delivery and
   concurrency, missing data, partial permissions, capacity, monitoring,
   recovery, upgrade or migration, coexistence with legacy components and
   unresolved source questions. Ask grouped questions for material gaps; record
   unanswered items as open questions or constraints with owners when known.
5. For integrations, document the owner and direction of each relevant field
   or data set. If ownership is missing or conflicts, surface the conflict for
   the responsible stakeholder instead of choosing an owner. Describe the
   happy path, how failure is detected, safe retry and reconciliation. Where
   duplicate delivery is possible, propose how repeated messages avoid
   duplicate changes and identify any guarantees that still need verification.
   Treat freshness targets as requirements, not proven service levels.

## 3. Deliver

Write in the user's language, keeping technical identifiers unchanged. Include:

1. **Context and scope**: draft status, sources and their status, business and
   technical context, inclusions and exclusions.
2. **Drivers and traceability**: driver, source, implication and linked ADR
   or uncovered status.
3. **Architecture decision records**: context, linked drivers, alternatives,
   proposed or pending decision, rationale, consequences and validation.
4. **Components and data**: responsibilities, boundaries, relevant data
   ownership and lifecycle; use a text diagram only when it clarifies the flow.
5. **Runtime flows and cross-cutting concerns**: success and failure paths,
   security, reliability, recovery, observability, performance and
   upgrade/migration as applicable.
6. **Constraints and open questions**: sources, risks, unverified product
   behavior, validation steps and decision owners where known.

Finish with the decisions requiring human review and the next validation step.
Never mark the architecture approved, change source files or make live system
changes. Create a file only if requested and supported by the host; ask before
overwriting or transmitting anything. Otherwise return the Markdown in the
conversation.
