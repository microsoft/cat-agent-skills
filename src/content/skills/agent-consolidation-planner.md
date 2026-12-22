---
name: Agent Consolidation Planner
description: "Explore your agent inventory, review governance gaps, assess functional overlap, and discover line-of-business opportunities from supplied CSV exports."
platforms: [Cowork]
type: plugin
category: agent-development
tags: [agent-inventory, governance, consolidation, agent-discovery, csv]
author: Alex Clark
authorUrl: "https://github.com/alexc-MSFT"
authorGithub: alexc-MSFT
version: 1.5.5
coverColor: "#5B47E0"
bundle: bundles/agent-consolidation-planner.zip
licenseFile: LICENSE
---
Agent Consolidation Planner brings four focused skills to supplied Microsoft 365 agent inventory exports and optional usage reports: Agent Explorer answers questions about agents and their declared capabilities; Agent Governance Review produces evidence-backed reports and proposed remediation plans; Agent Consolidation Planner assesses overlap and migration considerations; and LOB Agent Discovery combines reusable capabilities with user-supplied business needs and owner contributions to propose line-of-business blueprints. Exact agent IDs and source references support findings. Missing usage stays unknown, and proposals never imply completed changes or permission to reuse private material. All skills are advisory and file-based. Use them in Copilot Chat or Cowork where your client supports plugin skills, Python 3, and private working files. No live Graph connection, tenant credentials, owner outreach, deployment, or governance writes are included.

> **Cowork plugin.** This is a Microsoft 365 Copilot **Cowork** app package (a `.zip` bundling the skills and connectors below). It installs on Cowork only.

## Skills in this plugin

- **agent-explorer** — Use for questions about what an agent is, what a named agent does, its owner, instructions, declared capabilities, knowledge sources, status or reported usage, and which supplied agents match a purpose or filter. Answer conversational inventory questions without forcing a consolidation whitepaper. General concepts need no inventory; tenant-specific answers require supplied evidence. Read-only, file-based; no live tenant lookup.
- **agent-governance-review** — Use for agent governance reports, inventory posture summaries, ownership or evidence gaps, reported risks, exposure reviews, reviewable remediation plans, and recording governance decisions. Review supplied inventory and optional usage files with evidence-backed reporting and action-plan safeguards. Produces advisory reports and proposals only; never blocks, unblocks, reassigns, resolves live permissions, or writes to a tenant.
- **agent-consolidation-planner** — Use for agent consolidation plans, duplicate or overlap analysis, consolidation whitepapers, migration priorities, and retaining specialist agents. Analyse a supplied Microsoft 365 admin center Agents inventory CSV and optional usage report; legacy Graph exports also supported. For simple agent lookups use Agent Explorer; governance reviews and contribution-led LOB discovery have separate sibling skills when installed. Read-only and file-based, without live tenant credentials.
- **lob-agent-discovery** — Use for crowdsourcing line-of-business (LOB) agent ideas, gathering business needs and owner contributions, discovering reusable capabilities, identifying unmet demand, and proposing LOB blueprints or a contribution backlog. Combine supplied inventory with user-provided needs and approved contributions; distinguish inferred opportunities from confirmed demand and reuse permission. Read-only: no outreach, publishing, agent creation, or deployment.

## Install

1. Download the plugin package (the `.zip` on this page).
2. Upload it to your tenant via **M365 admin center › Manage apps › Upload custom app**, or sideload it for testing with the [Microsoft 365 Agents Toolkit CLI](https://learn.microsoft.com/en-us/microsoftteams/platform/toolkit/microsoft-365-agents-toolkit-cli) (`atk install --file-path <zip> --scope Personal`).
3. Open **Cowork › Sources & Skills › Plugins** and enable it from the **Discover** section.

See [Build plugins for Copilot Cowork](https://learn.microsoft.com/en-us/microsoft-365/copilot/cowork/cowork-plugin-development) for details.
