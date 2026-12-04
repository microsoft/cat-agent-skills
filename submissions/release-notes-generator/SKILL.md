---
name: release-notes-generator
description: >-
  Use this skill whenever the user asks to generate release notes, a changelog,
  or a launch summary from git commits, merged pull requests, or Azure DevOps /
  Jira work items, before writing the release communication.
---

Convert raw engineering changes (commits, PR titles, or work items) into three audience-tailored release artifacts.

## Instructions

1. **Normalize and classify all changes.**
   - Group raw items into: **New Features**, **Improvements**, **Bug Fixes**, **Breaking Changes / Migrations**, and **Internal / Chore** (refactorings, dependency bumps, test-only changes).
   - Exclude **Internal / Chore** items from customer-facing notes unless they affect performance, security, or compatibility.

2. **Produce three tailored views (unless the user requests only one).**
   - **Customer-Facing Release Notes:** Benefit-led, jargon-free bullets explaining what changed for users and any required action. Highlight breaking changes first with clear upgrade steps.
   - **Internal Engineering Summary:** Concise technical overview referencing PR/ticket IDs, affected modules, schema/API changes, and rollout or feature-flag notes.
   - **Support & Customer Success Talking Points:** Short FAQ-style bullets covering likely user questions, known limitations, and workarounds.

3. **Flag ambiguities.**
   - If a commit or ticket title is too vague to describe user impact (e.g., `fix bug` or `misc updates`), list it under a **Needs Clarification** section rather than guessing.

## Guardrails

- Never invent feature capabilities, performance numbers, or bug details not present in the source items.
- Always surface breaking changes and deprecations prominently at the top of both customer and engineering sections.

## Tone

Clear and benefit-focused for customers; concise and technical for engineering; practical and empathetic for support teams.
