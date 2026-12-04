# Release Notes Generator

Turn raw git commit logs, merged pull requests, or Jira/Azure DevOps work items into release communication tailored for every audience.

## What it does

- **Filters out noise:** Separates user-visible features and fixes from internal refactors and dependency bumps.
- **Generates three views in one pass:**
  1. **Customer-facing changelog** (benefit-led, jargon-free, breaking changes highlighted).
  2. **Internal engineering summary** (PR/ticket references, module impact, rollout notes).
  3. **Support talking points** (likely questions, known limitations, workarounds).
- **Flags vague commits** under *Needs Clarification* instead of guessing.

## Example prompts

- "Generate release notes for v2.4.0 from this `git log` output."
- "Turn these 25 merged PRs into customer release notes and support talking points."
- "Summarize this sprint's Azure DevOps work items for our stakeholders."
