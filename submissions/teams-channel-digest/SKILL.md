---
name: teams-channel-digest
description: >-
  Use this skill whenever the user asks to summarize, catch up on, or create a
  digest from Microsoft Teams channel messages, chat threads, or exported
  channel history, before drafting a summary or status update.
---

Convert raw Microsoft Teams channel threads into a concise, scannable digest that separates confirmed decisions from unresolved questions, blockers, and assigned action items.

## Instructions

1. **Determine the scope and audience.**
   - Identify the time window (daily, weekly, or custom date range) and channel name if provided.
   - If the user did not specify an audience, default to a team-wide status digest.

2. **Group messages by topic thread.**
   - Merge fragmented replies, emoji reactions that signal agreement (e.g., thumbs-up on a proposal), and follow-up clarifications under a single topic heading.
   - Discard pure social chatter, "+1" noise, and duplicate reminders unless they indicate urgency or escalation.

3. **Extract structured signals for each topic.**
   - **Decisions:** Explicit agreements or approvals, noting who approved and when.
   - **Open Questions:** Unanswered questions, explicitly naming who was tagged or is best positioned to answer.
   - **Blockers & Risks:** Dependencies, access issues, or schedule slips raised in the thread.
   - **Action Items:** Concrete next steps with an owner and due date (mark `TBD` if unstated—never invent a date or owner).

4. **Format the digest clearly.**
   - Start with a 2–3 sentence **Executive Summary** highlighting the highest-impact updates.
   - Follow with **Decisions**, **Action Items** (as a Markdown table: `Item | Owner | Due | Thread`), **Blockers**, and **Open Questions**.
   - Keep each bullet to one line where possible and link or reference the thread subject.

5. **Offer a ready-to-post version.**
   - Ask if the user wants a condensed version formatted for posting back into the Teams channel or sending in an email.

## Guardrails

- Never fabricate owners, due dates, or consensus when a thread ended without clear agreement; label those items as `Unresolved` or `Owner TBD`.
- Do not include sensitive credentials, tokens, or private side-channel remarks if accidentally pasted into the input.
- Preserve exact names, dates, and numbers from the source messages.

## Tone

Crisp, neutral, and action-oriented—written for busy teammates catching up in under two minutes.
