# Power Platform Well-Architected Reviewer

An architecture-review agent skill for **Microsoft Copilot Studio** and **Microsoft 365 Copilot Cowork** that audits Power Platform and Copilot Studio solution designs against all **5 Power Platform Well-Architected pillars**, the **6 Microsoft Responsible AI principles**, and the guidance in the **Power Platform Architecture Center**, producing a scorecard suited to an architecture board or FastTrack-style readiness review.

## What's Included

| File | Purpose |
| :--- | :--- |
| `SKILL.md` | Review methodology, core design-decision checks, and 4-step audit workflow |
| `references/well-architected-and-rai-checklist.md` | Detailed review criteria across Reliability, Security, Operational Excellence, Performance Efficiency, Experience Optimization, and Responsible AI |
| `assets/architecture-review-scorecard.md` | Standardized Markdown scorecard template with reproducible verdict rules |

## Scope

The verdict is this skill's advisory assessment, not an official Microsoft, FastTrack or architecture-board decision. The agent judges each check by its principle, however the document phrases it, and reviews Markdown, diagrams, PDFs and slide decks alike.

## How It Differs from `enterprise-agent-design-authority`

[`enterprise-agent-design-authority`](https://github.com/microsoft/cat-agent-skills/tree/main/submissions/enterprise-agent-design-authority) is a broad design-authority review of Copilot Studio and enterprise AI solutions: business context, ten architecture pillars, TOGAF and Cloud Adoption Framework principles, and a maturity level. Use it to decide whether an enterprise agent programme is ready to build.

This skill is narrower and more platform-specific. Use it when the design is a Power Platform solution (Power Apps, Power Automate, Dataverse, with or without Copilot Studio) and the question is whether it meets the **Power Platform Well-Architected** pillars:

| | `enterprise-agent-design-authority` | This skill |
| :--- | :--- | :--- |
| **Scope** | Copilot Studio and enterprise AI architecture | Power Platform solutions, with or without generative AI |
| **Framework** | Well-Architected, CAF, TOGAF, Responsible AI | The 5 Power Platform Well-Architected pillars, plus Responsible AI only when generative AI is used |
| **Platform checks** | General Copilot Studio best practice | Managed Environments, DLP, Managed Solutions, Connection References, Environment Variables, custom connectors, Dataverse capacity and throttling |
| **Output** | Maturity level and build-readiness decision | Pillar scores 1–5 and a Ready / Needs Revision / Not Ready verdict from fixed rules |

The two work together: run the design authority review for the overall programme, and this one for each Power Platform workload within it.

## Example Prompts to Test

1. **Full Proposal Audit:**
   *"Review this Power Apps + Node.js + Dataverse architecture proposal for FastTrack readiness and flag any missing Well-Architected controls or open design decisions."*
2. **Copilot Studio Security & RAI Check:**
   *"Audit our Copilot Studio + ServiceNow IT Support agent design for DLP isolation, ACL security trimming, and Responsible AI compliance."*
3. **Diagram Topology Review:**
   *"Check whether our architecture workflow matches Microsoft Power Platform Architecture Center standards—we currently have Entra ID between Users and the App and no Correlation IDs."*

## Reference Links
- [Microsoft Power Platform Well-Architected](https://learn.microsoft.com/power-platform/well-architected/)
- [Power Platform and Copilot Studio Architecture Center](https://learn.microsoft.com/power-platform/architecture/)
- [Microsoft Responsible AI Standard](https://www.microsoft.com/ai/responsible-ai)

