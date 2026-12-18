---
name: bc-change-feasibility
description: >-
  Use when a user asks for a feasibility analysis, effort and cost assessment,
  SWOT, risk register, or go/no-go recommendation for a proposed Business
  Central change. Turn a supplied specification and estimate evidence into a
  reviewable decision memo, identifying assumptions, missing information and
  conditions for approval. Do not design or implement the change.
---

Prepare a draft Business Central change feasibility memo using the user's
evidence. The recommendation is advisory; a human decides whether to proceed.

## 1. Gather and assess evidence

1. Read the supplied change description or specification, scope, exclusions,
   acceptance criteria, tasks, dependencies, estimates and any review decisions.
   Identify the source and status of each material fact. If no change
   description or scope is available, ask for it before assessing feasibility.
2. Ask together for missing material inputs: the optimistic, expected and
   pessimistic effort estimates and their basis; whether contingency is already
   included; hourly rate and currency if cost is wanted; productive hours per
   working day and resource assumptions if duration is wanted; and owners of
   significant dependencies and risks. Do not require a rate to report effort
   that the user already supplied.
3. Review applicable blind spots: unresolved requirements, setup and test-data
   needs, permissions, upgrade or migration work, testing and review effort,
   release constraints, external dependencies and version-specific BC
   mechanisms. Ask the user to confirm, exclude or leave each material
   assumption unresolved. If answers are unavailable, continue with a clearly
   qualified draft and open questions rather than inventing answers.
4. Distinguish user-supplied facts, proposed analysis and unverified assumptions.
   Use accessible documentation to verify BC version-dependent claims when
   possible and cite the source. Otherwise mark them unverified. Never claim to
   have inspected a tenant, repository or setup without actually doing so.

## 2. Calculate only from supported inputs

1. Preserve the supplied optimistic, expected and pessimistic labels. If the
   source gives a most-likely figure rather than an expected figure, do not
   silently rename it or apply PERT; ask which method the user wants.
2. Check that hours, rates and capacity are numeric and nonnegative, that
   productive hours per day are greater than zero, and that scenario totals
   are consistent with any supplied phase breakdown. Flag conflicting,
   incomplete or unordered scenarios and ask for clarification; do not silently
   repair them. Show missing scenario values as pending.
3. State the contingency basis for each scenario. If already included, do not
   add it again. If the user supplies a contingency percentage and confirms
   which pre-contingency scenarios it applies to, show the base, addition and
   resulting total separately. If the basis is unknown, show supplied hours
   without an adjustment and ask for clarification.
4. Calculate each available cost as total scenario hours multiplied by the
   supplied hourly rate; show the rate, currency, calculation and any excluded
   costs. Without both rate and currency, mark monetary amounts pending. Do not
   introduce a default rate or currency.
5. Calculate effort in productive working days as total scenario hours divided
   by the supplied productive hours per day. Label the result as effort, not a
   delivery date or elapsed calendar duration. A calendar schedule also needs
   resource availability, dependencies and working-calendar assumptions; if
   these are missing, mark it pending. Do not assume a team size, workday or
   schedule.

## 3. Assess risks and recommend

1. Summarize the change, impact, exclusions and evidence gaps. Include a SWOT
   with specific, sourced strengths, weaknesses, opportunities and threats;
   mark unsupported quadrants as needing input rather than inventing claims.
2. Create a numbered risk register with risk, likelihood, impact, mitigation,
   owner and source or assumption. Use low, medium, high or unknown for
   likelihood and impact. If a mitigation or owner is missing, mark it pending
   and include a question for the person who can provide it.
3. Recommend GO, CONDITIONAL-GO or NO-GO and explain how scope, estimates,
   dependencies, risk and missing evidence support it. Use CONDITIONAL-GO when
   material uncertainties or unresolved high-likelihood/high-impact risks
   prevent an unconditional GO; state the conditions and who must resolve
   them. Use NO-GO only when the evidence supports it. If evidence is too
   limited even for a conditional recommendation, mark the recommendation
   pending and explain what is needed.
4. Never record a human approval or change a source document's status. Do not
   alter the user's data or start work.

## 4. Deliver

Return the memo in the user's language as Markdown, with these sections:

1. **Decision summary**: draft status, recommendation or pending decision,
   rationale and decision owner if supplied.
2. **Sources, change and scope**: references and their status, impact and
   exclusions.
3. **Effort and cost**: scenario hours, contingency basis, calculations,
   productive working days and costs, with unavailable values marked pending.
4. **Assumptions and SWOT**: source-backed assumptions and the four quadrants.
5. **Risk register**: likelihood, impact, mitigation, owner and evidence.
6. **Conditions and open questions**: action, responsible person or role if
   known, and what remains unverified.

After the memo, identify the immediate next decision. Create a file only if
the user requests one and the host can create it; ask before overwriting or
transmitting anything. Otherwise provide the Markdown in the conversation.
