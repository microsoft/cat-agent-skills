# AI-Generated File Transparency (Copilot Studio and Copilot Cowork)

This skill adds descriptive AI markers to the file properties of Word, PowerPoint, Excel, and PDF files that Copilot Studio agents or Copilot Cowork create or edit. Anyone who opens a file's properties can see that AI made or changed it.

| Property | New files | Edited files (Word, PowerPoint, Excel) |
| --- | --- | --- |
| Author | AI | Original author kept, except library placeholders |
| Last Modified By | AI (Office files) | AI |
| Tags | AI-generated | AI-edited added, existing tags kept |
| Comments | Generated with AI by Copilot Studio (PDF: Subject field) | Human-written comments kept; empty, library, or generated comments become Edited with AI by Copilot Studio |
| Custom properties | `AI_Used`, `AI_Capability` | `AI_Used`, `AI_Capability` |

**Product naming:** The bundled helper currently writes fixed Copilot Studio values, including `AI_Capability`, Comments/Subject, and PDF Creator, even when invoked in Copilot Cowork. It does not detect the host product or substitute "Copilot Cowork".

## Setup

Add the skill to an agent with Python file generation available. The runtime needs `python-docx`, `python-pptx`, `openpyxl` (3.1 or later), and `reportlab`. Confirm that the runtime can access `scripts/ai_file_metadata.py`.

Add this to the agent's instructions:

```text
Invoke the ai-generated-file-transparency skill whenever you generate a new DOCX, PPTX, XLSX, or PDF, or edit an existing DOCX, PPTX, or XLSX, whether or not the user asks for metadata. Save edits as a new copy with the edit helpers; keep the original author.
Use the creation and verification helpers before returning a new file. Give a verified receipt and release the file only after the delivered bytes are verified and all applicable approval, labeling, and publication gates pass. If verification or the approved delivery path fails or is unavailable, withhold the file and say why. Never modify signed, encrypted, protected, or labeled files, and never edit an existing file the user did not ask you to change. Use an approved generation/finalization/verification action for connector-created deliverables; do not treat a connector's success response as verification.
```

See `references/maker-guide.md` for rollout guidance, smoke tests, and Microsoft Learn references. Local regression tests are included under `scripts/tests/`.

## Limits

- It refuses protected, signed, encrypted, or labeled files.
- It does not edit existing PDFs, or Excel workbooks with charts, images, pivot tables, macros, external links, or other unsupported parts.
- Edits are saved as a new copy; the source file is never overwritten.
- Agents use it when their instructions or the skill's description trigger it. Prompt-driven activation is not enforcement.
- Connector-created files need an approved creation, finalization, and verification workflow; the helper does not download and patch them.
- File properties can be edited or removed. They are not a watermark, a Content Credential, a signature, or proof of authorship.

## Compliance note

This is an optional transparency aid, not EU AI Act Article 50 compliance. It does not establish compliance or replace Microsoft's platform-level marking, official guidance, or applicable policy and approval gates.
