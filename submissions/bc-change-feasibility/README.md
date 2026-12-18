# Business Central Change Feasibility

Turn a proposed Business Central change into a reviewable feasibility memo.
The skill organizes supplied effort estimates, calculates supported costs and
productive working days, and highlights assumptions, SWOT, risks and decisions.
It does not create technical designs, inspect a tenant or approve a project.

## Before you start

Provide a change description or draft specification, its scope and exclusions,
and any task and estimate evidence. Hourly rate, currency, productive hours
per day and contingency treatment are needed only for the corresponding
calculations. Remove confidential information before sharing documents.

The skill works from supplied information and dialogue. A documentation search
tool can help verify Business Central behavior, but is not required: statements
that cannot be verified are labeled accordingly. A file tool is needed only if
you want the memo saved as a file.

Cowork, Copilot Studio and Scout are listed as **provisional targets**. Host
testing has not yet been performed; verify the workflow on each host before
relying on a platform compatibility claim.

## Example

Ask: "Should Contoso fund this invoice validation change?" Supply optimistic,
expected and pessimistic totals of 16, 24 and 40 hours, respectively, including
contingency; a rate of EUR 90 per hour; six productive hours per day; and an
unresolved dependency on another extension.

Expected output: scenario costs of EUR 1,440, EUR 2,160 and EUR 3,600; four
productive working days for the expected scenario; and the dependency as a
risk with an owner or an open question. These are expected results, not an
observed host test. Without the rate, the supplied hours remain visible and
costs stay pending.

## Credit and license

Adapted from the
[Business Central analysis generator at commit `3cfc7c1`](https://github.com/fernandoartalf/AL-Copilot-Skills-Collection/tree/3cfc7c138644678bbb1ab5828356d9dd1a99d3a5/skills/documentation-bc-analysis-generator),
authored by Fernando Artigas with Raul Bogajo as co-author. The source is
licensed under MIT; the original copyright and permission notice is included
in the bundled `LICENSE`.

The adaptation replaces editor-specific tools, repository scanning, fixed
rates and paths, sibling JSON and Word-converter dependencies with
evidence-based dialogue and a standalone Markdown memo.
