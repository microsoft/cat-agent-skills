# Business Central Architecture Decisions

Turn a Business Central design brief or technical specification into a draft
architecture document. The skill compares alternatives, traces decisions to
requirements, and describes component responsibilities, data ownership,
runtime flows and risks. An architect reviews and approves the result.

## Before you start

Provide a design brief or requirements, the relevant Business Central version
and deployment model, the current landscape, and known constraints. For an
integration, include the systems involved, who owns each data set, and your
reliability and freshness requirements. Redact confidential information before
sharing documents.

The skill works from supplied evidence and dialogue. A documentation search
tool can verify product-specific claims; without it, the skill marks those
claims as unverified. A file tool is needed only if you want to save the
document.

Cowork, Copilot Studio and Scout are listed as **provisional targets**. Host
testing has not yet been performed; verify the workflow on each host before
relying on a platform compatibility claim.

## Example

Ask for an architecture for synchronizing customers between Business Central
and Dataverse. Specify that Sales owns prospect contact details, Finance owns
credit limits, updates should be fresh within 15 minutes, and messages may be
delivered more than once.

Expected output: a field-ownership matrix, at least two alternatives, a
justified draft decision, and proposed duplicate-safe processing with failure
detection, retry and reconciliation. If ownership is not supplied, the
document surfaces it as an unresolved decision. These are expected results, not
an observed host test.

## Credit and license

Adapted from the
[Business Central architecture generator at commit `3cfc7c1`](https://github.com/fernandoartalf/AL-Copilot-Skills-Collection/tree/3cfc7c138644678bbb1ab5828356d9dd1a99d3a5/skills/documentation-bc-architecture-generator),
authored by Fernando Artigas with Raul Bogajo as co-author. The source is
licensed under MIT; the original copyright and permission notice is included
in the bundled `LICENSE`.

The adaptation replaces editor-specific tools, repository scanning, fixed
paths, sibling JSON and Word-converter dependencies with evidence-based
dialogue and a standalone Markdown document.
