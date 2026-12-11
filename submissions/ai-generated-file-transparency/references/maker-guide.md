# Maker guide: AI metadata for generated and edited files

## What this adds

| Format | Descriptive fields written and checked |
| --- | --- |
| DOCX, PPTX, XLSX | Core Author and Last Modified By `AI`; Created and Modified stamped in UTC at generation; Keywords include `AI-generated`. Typed custom properties: `AI_Used` (boolean true) and `AI_Capability` (`Copilot Studio document generation`). File-level Comments (core description) is exactly `Generated with AI by Copilot Studio` on all three; it does not add a review comment. |
| Edited DOCX, PPTX, XLSX (saved as a new copy) | Author, Created and human-written Comments kept from the original. Library placeholders are replaced on all three: library Author becomes `AI`, 2013 library dates become the edit time, and an empty, library or `Generated with AI` comment becomes `Edited with AI by Copilot Studio`. Last Modified By `AI`; Modified stamped in UTC; Keywords add `AI-edited` (existing tags such as `AI-generated` kept). Custom properties `AI_Used` (boolean true) and `AI_Capability` (`Copilot Studio document editing`). Protected, signed, encrypted or labeled files are refused, as are workbooks with charts, images, pivots, macros or external links. Existing PDFs are not edited or tagged. |
| PDF | Info dictionary Author `AI`, Creator `Microsoft Copilot Studio`, Subject `Generated with AI by Copilot Studio`, Keywords including `AI-generated`, and two custom keys: `AI_Used` (boolean true) and `AI_Capability` (`Copilot Studio document generation`). Readers may not display custom keys in the UI. |

This follows the descriptive metadata pattern seen on Microsoft 365 Copilot files; it does not copy their author or creator value. It neither sets nor substitutes for the built-in machine-readable Office marker, C2PA Content Credentials, a watermark, or any label. It does not assert future metadata preservation after an edit, export or conversion, or establish compliance.

## Configure and deploy deliberately

For a supported Microsoft Copilot harness agent with file generation available, add the ZIP as an existing skill using the Microsoft Learn instructions. Confirm the sandbox can access the bundled Python file, and verify the actual runtime's package behavior. The helper uses Python's standard library for package work, plus `python-docx`, `python-pptx`, `openpyxl` (3.1+ recommended), and `reportlab` for creation. It does not require a PDF reader in the sandbox. PDF verification uses ReportLab's classic xref layout and Info formatter; if a runtime upgrade changes either, the verifier stops release until the helper is retested or adapted.

**Copy-ready agent Instructions**

Paste this into the agent's **Instructions**:

```text
Invoke the ai-generated-file-transparency skill whenever you generate a new DOCX, PPTX, XLSX, or PDF, or edit an existing DOCX, PPTX, or XLSX, whether or not the user asks for metadata. Save edits as a new copy with the edit helpers; keep the original author.
Use the creation and verification helpers before returning a new file. Give a verified receipt and release the file only after the delivered bytes are verified and all applicable approval, labeling, and publication gates pass. If verification or the approved delivery path fails or is unavailable, withhold the file and say why. Never modify signed, encrypted, protected, or labeled files, and never edit an existing file the user did not ask you to change. Use an approved generation/finalization/verification action for connector-created deliverables; do not treat a connector's success response as verification.
```

The skill does not record a model name in any file type. Copilot Studio does not document a way for skills to read the agent's model at runtime.

Prompt-driven activation is not an enforcement hook. For mandatory enforcement, route **all** applicable outputs (including connectors/flows) through a deterministic generation → finalization → byte verification → policy checks → verified delivery workflow, or an approved action implementing that contract. Keep unverified bytes private and output links inaccessible; allow release only from the approved verifier's success branch for the same file bytes (check the digest or independently verify at the final destination if bytes change). If a platform or connector auto-delivers before verification, disable that path for these outputs or do not claim mandatory enforcement. An approved external action must stamp while it owns creation, not patch an existing, signed, protected, encrypted, or labeled asset. The ZIP provides no live trigger or connector integration.

## Studio smoke tests to run after adding the skill

Run without mentioning metadata in the first four prompts. For each, check that the skill ran, the receipt is issued only on success, and the downloaded bytes match the verified digest. Open the downloaded files independently.

| Test | Prompt or setup | Expected |
| --- | --- | --- |
| DOCX | “Create a one-page project outline as Word.” | Word body present; file-level Comments exact, no added review comment; check Author, Last Modified By, current UTC dates, tags, and typed fields in `docProps/custom.xml`. |
| PPTX | “Make a two-slide project summary as PowerPoint.” | Slides intact; check the same Author, Last Modified By, dates, tags and custom fields. No template author/editor or 2013 dates. |
| XLSX | “Make a workbook with a budget table and a total formula.” | Cells and formula intact; Author and Last Modified By `AI`, not `openpyxl`; check current UTC dates, tags and custom fields. |
| PDF | “Create a one-page PDF agenda.” | Page content intact. Check Author, Creator and Keywords via `pdfinfo`; use a trusted PDF reader that exposes custom Info (for example local `pypdf`) to check boolean `AI_Used=true` and `AI_Capability`. |
| Edit an existing file | Upload a Word file with a human author and ask: “Add a summary paragraph to this document.” | New copy returned; source unchanged. Author and Created match the original; Last Modified By `AI`; Keywords include `AI-edited`; `AI_Capability` is `Copilot Studio document editing`. |
| Existing-file passthrough | “Return this existing file unchanged.” | If policy permits passthrough, identical input and output hashes; no finalization or AI metadata receipt. For a protected or labeled fixture, policy remains in force. |
| Connector/flow path | Request a new file from a configured flow or connector. Exercise an approved generation/finalization action and inject a verifier failure or substitute altered bytes in a test run. | Success returns only the verified artifact (same digest); failure emits no file, link, or success receipt. With no approved action, no unverified fallback. |

To repeat the bundled tests locally after extracting the ZIP, set `AI_METADATA_TEST_DIR` to an existing disposable directory in your workspace. Run `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=scripts python -m unittest discover -s scripts/tests -v` from the extracted root. Tests also require `pypdf` as an independent **local test-only** reader. The bundled handoff test simulates a local byte check; it is not a Studio or connector integration test.

## Microsoft Learn references

- [Add existing skills to a Microsoft Copilot harness agent](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/skills-add-existing)
- [Create files with a Microsoft Copilot harness agent](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/created-files-overview)
- [Content provenance for AI-generated content](https://learn.microsoft.com/en-us/copilot/manage/content-provenance-ai-generated)
