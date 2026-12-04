# Business Central User Story Discovery

Turns a stakeholder request or workshop notes into a reviewable Business Central user story. The skill interviews the process owner, keeps confirmed standard Business Central behavior apart from the customer's requested behavior, and returns a Markdown draft with testable acceptance criteria, exclusions, open questions and a pending approval status.

It answers "what should this change do, and how will we know it does?" It does not produce a technical specification, AL code, an estimate or an architecture decision. Those are separate skills.

## Before you start

- Host: Copilot Studio. Upload the skill folder (zipped with `SKILL.md` at the root) under Build, Skills, Add skill.
- Nothing to connect. The skill works from your notes and answers.
- If the agent has a Microsoft Learn search tool, the skill uses it to verify standard behavior. Without one, every product-behavior statement is marked as not verified.
- The skill never reads your tenant. Paste setup values (for example a default dimension or posting setup) if they matter, and it cites them as supplied by you.

## How to use it

Describe the requirement in plain language, for example:

> Contoso Finance wants every sales invoice line to carry a department before posting.

The agent asks one grouped round of questions (actor, pain points, scope, exclusions, owner, preparer), then a grouped review of corner cases where you choose in scope, out of scope or unclear. It then drafts the story.

## Example

Answers to the interview: the pilot concerns G/L account lines, a blank department must block posting, credit memos are out of scope.

Expected result (acceptance criteria for a run, not an observed result):

- A blank-department failure case, a valid-department case and a credit-memo exclusion appear as acceptance criteria.
- The current-situation section separates the customer's requested rule from standard behavior, and names the standard dimension setup option to check before assuming a gap.
- The status is draft and approval is pending.
- With no policy owner, or without Learn access, the draft records an open question or marks behavior as not verified. It never claims to have inspected tenant settings.

## Good to know

- One story per request. Several requirements are written one at a time.
- The id is `US-TBD` unless you provide one.
- The output is Markdown in the conversation. Ask for a file only if your agent has a file tool.

## Credit and license

Adapted from the `documentation-bc-user-story-generator` skill of the AL Copilot Skills Collection ([source at commit 0a0479d](https://github.com/fernandoartalf/AL-Copilot-Skills-Collection/tree/0a0479d24e29c4f72174fd50eb7ab9e53c16b196/skills/documentation-bc-user-story-generator)), MIT license, Copyright (c) 2026 Fernando Artigas Alfonso.

Adaptations: the editor-specific interview tool, repository folder scanning, OpenSpec id allocation, the sibling JSON output, section-key anchors and the Word-conversion steps were removed. Fact, request and unverified behavior are now labeled separately, and output is delivered in the conversation.

This submission is released under the MIT license of this repository. The original notice follows.

```
MIT License

Copyright (c) 2026 Fernando Artigas Alfonso

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
