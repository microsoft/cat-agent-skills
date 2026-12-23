# Business Central Technical Specification

Turn an approved Business Central user story into a draft AL technical
specification. The skill maps acceptance criteria to proposed design elements
and test scenarios, while identifying object impacts, dependencies and open
decisions. It does not write AL code or approve the design.

## Before you start

Provide the approved story, its acceptance criteria and approval evidence.
For more complete results, include the BC and runtime versions, app manifest
or ID ranges, naming affix, relevant object and used/reserved-ID inventory,
and evidence for extension points. Redact confidential information before
sharing documents.

The skill works from supplied evidence and dialogue. A documentation search
tool can verify product-specific claims; without it, affected details remain
unverified. A file tool is needed only if you want to save the specification.

Cowork, Copilot Studio and Scout are listed as **provisional targets**. Host
testing has not yet been performed; verify the workflow on each host before
relying on a platform compatibility claim.

## Example

Provide an approved story to record a dispatch reference, with AC-01 for entry
and AC-02 for retention on posting. Supply the `CTO` affix, an allowed range
of 50100–50149, and a complete inventory showing 50100–50104 occupied for the
proposed object type.

Expected output: both criteria map to design elements and tests, and any
proposed IDs respect the supplied inventory. Without posting-path evidence,
the extension point stays pending; without a complete inventory, IDs stay
pending. A draft story stops at the approval gate. These are expected results,
not observed host tests.

## Credit and license

Adapted from the
[Business Central technical specification generator at commit `3cfc7c1`](https://github.com/fernandoartalf/AL-Copilot-Skills-Collection/tree/3cfc7c138644678bbb1ab5828356d9dd1a99d3a5/skills/documentation-bc-technical-spec-generator),
authored by Fernando Artigas with Raul Bogajo as co-author. The source is
licensed under MIT; the original copyright and permission notice is included
in the bundled `LICENSE`.

The adaptation replaces editor-specific tools, repository scanning, fixed
paths, sibling JSON, Word conversion and mandatory phase-plan generation with
evidence-based dialogue and a standalone Markdown specification.
