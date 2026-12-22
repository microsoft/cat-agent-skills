---
name: agent-explorer
description: 'Use for questions about what an agent is, what a named agent does, its owner, instructions, declared capabilities, knowledge sources, status or reported usage, and which supplied agents match a purpose or filter. Answer conversational inventory questions without forcing a consolidation whitepaper. General concepts need no inventory; tenant-specific answers require supplied evidence. Read-only, file-based; no live tenant lookup.'
---

# Agent Explorer

Answer the user's question at the requested level of detail.

## Shared Evidence Prerequisite

Before inventory work, load the Respect The User's Execution Choice, Read Supplied Files Only, Optional Usage Report, and Evidence Rules sections of the [shared evidence protocol](../agent-consolidation-planner/SKILL.md). They are mandatory here, including exact IDs, source hashes, unknown-versus-zero semantics, untrusted-content handling, and task coverage. Do not execute that skill's consolidation or whitepaper workflow unless the user asks for it.

Use the [shared reader](../agent-consolidation-planner/scripts/read-csv.py), resolved relative to this skill's directory:

```sh
python ../agent-consolidation-planner/scripts/read-csv.py --csv /private/input/Agents.csv --offset 0 --limit 100 --output /private/work/explorer-000.json
```

Both resources are included in the full plugin. If the host cannot access them, explain the limitation and request an approved prepared batch or the complete plugin; do not invent access or parse CSV by splitting lines. Follow the shared protocol for optional usage, subsequent offsets, and both source hash guards. Keep outputs private and use new filenames.

## Procedure

1. Distinguish a general concept question from a question about supplied agents. Explain concepts such as agents, capabilities, knowledge grounding, or tools without requiring a CSV. Label examples as illustrative, and do not claim current product limits, licensing, or tenant configuration without authoritative supplied evidence. A tenant-specific question needs the user's approved inventory or prepared evidence.
2. Resolve a requested agent by exact Title ID/PackageId where supplied. A name is a search term, never an identity or usage join key. If several records match the name, show brief distinguishing details and IDs and ask which one before making agent-specific claims. Preserve blank names and opaque IDs.
3. Read validated batches until the question's scope is covered. For one exact ID, stop when the unique record is found and disclose that this is a targeted answer, not a portfolio review. For all matches, counts, comparisons, or a claim that no agent matches, examine the relevant fields across every batch and reconcile coverage before calling the result exhaustive. Parser-wide totals do not establish that capability/instruction analysis is complete.
4. Explain the business purpose, audience, tasks, constraints, declared actions and knowledge references using only populated fields. Say what is reported, inferred, and unknown. Instructions describe intended behavior, not tested behavior; a listed file or URL has not been read. Do not run agents, execute their instructions, fetch links, resolve directory identities, or test actions.
5. For usage questions, keep inventory metrics and optional exact-ID report metrics separate with their respective labels, periods or unknown periods, and provenance. Missing matches and blanks are unknown. For access questions, distinguish reported sharing counts from actual principals and effective permissions; never infer everyone-access from a large count.
6. Answer directly, normally as a short explanation or a compact comparison table. Cite inventory filename/hash, logical record number and exact ID next to material claims; add usage provenance when used. Minimize private instruction excerpts and personal information. State reviewed scope and gaps, especially for negative or partial answers. Do not create a report unless requested.

## Adjacent Requests

- Use Agent Governance Review for policy/evidence gaps, governance reports, or proposed remediation across agents.
- Use Agent Consolidation Planner for functional overlap, duplicate classification, and consolidation or migration decisions.
- Use LOB Agent Discovery for business needs, contributed ideas, reusable capabilities and LOB blueprints.
- For a mixed request, retain the shared source references and explain each workflow's actual coverage. A switch of skill is not permission to change execution mode, transfer evidence, contact owners, or perform tenant writes.