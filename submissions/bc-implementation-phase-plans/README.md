# Business Central Implementation Phase Plans

Turn an approved Business Central technical specification into a set of
developer-ready phase plans. Each plan links bounded tasks and tests to the
specification and its acceptance criteria, describes phase dependencies and
defines observable exit criteria. The skill does not implement code or approve
the plans.

## Before you start

Provide the approved specification, evidence of approval, its phase scopes and
acceptance criteria. Explicit phase dependencies and relevant application
context improve the result; unstated dependencies remain unknown. Redact
confidential information before sharing it with an agent.

The skill returns Markdown in the conversation. Saving files requires a host
with file-writing access and your authorization.

## Optional BCQuality guidance

Before delivery, the skill can send its combined draft through the preview
[`al-plan-guidance`](https://github.com/microsoft/BCQuality#preview-guidance-before-implementation)
capability and incorporate applicable cited guidance. BCQuality returns
read-only guidance; it does not rewrite the plans or prove the resulting code
is correct. The skill also works without BCQuality and clearly reports whether
guidance was completed, incomplete or not run.

Use a host that exposes `al-plan-guidance`, or give an agent access to a
complete BCQuality checkout and its
[integration instructions](https://github.com/microsoft/BCQuality/blob/main/docs/agent-consumption.md#plan-guidance-integration-preview).
If neither is available, you can run the draft in a compatible host and return
the complete report. A Copilot CLI plugin installation does not automatically
make the plugin available in another host. BCQuality is separately maintained,
its plan-guidance contract is in preview, and its installation is not included
in this skill. Review your host's data policies before sharing project inputs.

Cowork, Copilot Studio and Scout are **provisional targets**: neither the core
workflow nor BCQuality integration has been tested on those hosts. Availability
of another skill, checkout access and file tools depends on the host. Verify the
workflow in your environment before relying on a compatibility claim.

## Example

Supply an approved spec with P1 adding a table and field for AC-01, and P2
adding posting integration for AC-02 with an explicit dependency on P1. Ask
for implementation phase plans and optionally BCQuality guidance.

Expected: two plans with tasks and tests mapped to AC-01 and AC-02; P2 lists
P1 as a prerequisite and P1 lists P2 as a downstream consumer. If the spec
is not approved, a phase lacks scope, or the dependency graph contains a cycle,
the skill identifies the blocker instead of presenting completed plans. These
are expected results, not observed host-test results.

After implementation, use a separate code review, compiler, analyzers, tests
and human approval. A guidance report is not a substitute for those checks.

## Credit and license

Adapted from the
[Business Central phase plan generator at commit `3cfc7c1`](https://github.com/fernandoartalf/AL-Copilot-Skills-Collection/tree/3cfc7c138644678bbb1ab5828356d9dd1a99d3a5/skills/documentation-bc-phase-plan-generator),
authored by Fernando Artigas with Raul Bogajo as co-author. The source is
licensed under MIT; the original copyright and permission notice is included
in the bundled `LICENSE`.

The adaptation replaces editor-specific tools, fixed paths, automatic
sequential dependencies, sibling JSON and Word conversion with a portable
Markdown workflow and optional BCQuality guidance.
