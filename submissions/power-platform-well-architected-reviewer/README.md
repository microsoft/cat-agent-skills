# Power Platform Well-Architected Reviewer

An architecture-review agent skill for **Microsoft Copilot Studio** and **Microsoft 365 Copilot Cowork** that audits Power Platform and Copilot Studio solution designs against all **5 Power Platform Well-Architected pillars**, the **6 Microsoft Responsible AI principles**, and the guidance in the **Power Platform Architecture Center**, producing a scorecard suited to an architecture board or FastTrack-style readiness review.

## What's Included

| File | Purpose |
| :--- | :--- |
| `SKILL.md` | Core review methodology, anti-pattern detection rules, and 4-step audit workflow |
| `references/well-architected-and-rai-checklist.md` | Detailed review criteria across Reliability, Security, Operational Excellence, Performance Efficiency, Experience Optimization, and Responsible AI |
| `assets/architecture-review-scorecard.md` | Standardized Markdown scorecard template with reproducible verdict rules |
| `scripts/audit_architecture_markdown.py` | Zero-dependency Python pre-screener that flags missing Well-Architected sections, "and/or" hedging, unhosted runtimes, missing governance terms, a missing Responsible AI section and AI-draft disclaimers |

## Scope

The verdict is this skill's advisory assessment, not an official Microsoft, FastTrack or architecture-board decision. The pre-screen script is a quick pattern-based first pass over Markdown or text: it points the reviewer at likely gaps, and a clean pre-screen does not mean the architecture is Well-Architected. Diagrams, PDFs and slide decks are reviewed by the agent directly, without the script.

## Example Prompts to Test

1. **Full Proposal Audit:**
   *"Review this Power Apps + Node.js + Dataverse architecture proposal for FastTrack readiness and flag any missing Well-Architected controls or AI-generated filler."*
2. **Copilot Studio Security & RAI Check:**
   *"Audit our Copilot Studio + ServiceNow IT Support agent design for DLP isolation, ACL security trimming, and Responsible AI compliance."*
3. **Diagram Topology Review:**
   *"Check whether our architecture workflow matches Microsoft Power Platform Architecture Center standards—we currently have Entra ID between Users and the App and no Correlation IDs."*

## Reference Links
- [Microsoft Power Platform Well-Architected](https://learn.microsoft.com/power-platform/well-architected/)
- [Power Platform and Copilot Studio Architecture Center](https://learn.microsoft.com/power-platform/architecture/)
- [Microsoft Responsible AI Standard](https://www.microsoft.com/ai/responsible-ai)

