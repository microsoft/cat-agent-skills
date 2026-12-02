# PowerPoint Transitions — Portable

**[Download the portable skill ZIP (v1.0.2)](https://github.com/OfirGavish/copilot-skills/raw/67364a1a7373235ae39d7baedbff38f5bab7e97c/packages/powerpoint-transitions-portable.zip)** for Cowork, Microsoft Scout, or an agent using the Microsoft Copilot harness in Copilot Studio. The skill name is `powerpoint-transitions-portable`. This is not a ZIP of the repository or the [original Copilot in PowerPoint edition](https://github.com/OfirGavish/copilot-skills/tree/d713699f0bcb56b89cf989b076344384959c968d/.github/skills/powerpoint-transitions).

## Install

| CAT host | Steps |
|---|---|
| Cowork | **Plugins > Add > Upload**. Upload the ZIP unchanged, then start a fresh task and select `powerpoint-transitions-portable`. |
| Microsoft Scout | Extract the contents to `~/.copilot/skills/powerpoint-transitions-portable/` so `SKILL.md` is directly inside. Use a fresh local conversation with Python and access to a local `.pptx`. |
| Copilot Studio | In an unpublished Microsoft Copilot-harness agent, choose **Build > Skills > Add skill > Upload a skill**. Upload the complete ZIP and test in a fresh **Preview** chat. No publishing is necessary. |

If you previously installed `powerpoint-transitions`, keep or remove it independently. Do not overwrite that folder or rename the old ZIP. Choose the **portable** skill explicitly when both are available.

## What to try

Attach a deck and ask **"Use PowerPoint Transitions Portable to give this deck better transitions."** The skill asks for **Classic transitions only**, **Matched objects only**, or **Both** unless you already made a choice.

For a shared-layout example: **"Use Both. On consecutive slides with the same header and reflowing cards, prefer Morph. Skip uncertain object matches and fade into the demo section. Return a new editable deck."**

When a card's text changes but its layout role is recognizable, the helper can propose native Morph without renaming objects. It looks for a separate stationary object and a compatible moving object, not just a repeated default name. For a specific confirmed pair, it also supports explicit `!!` bindings. PowerPoint decides how unbound objects interpolate; preview the advance **from the preceding slide** to check what actually moves. Morph in the file is not proof of a smooth object path.

The Python 3.9+ editor uses the standard library. The host needs access to the **actual bundled script**, the input, and a way to return a new `.pptx`. It must not recreate the helper. Without a file writer the skill gives a plan rather than claiming delivery. A transition request leaves mixed-language text alone: cleanup requires a separate opt-in, writes a new file, and checks logical paragraph text after serialization. PowerPoint is useful for playback validation, not required by the Python editor.

## Validation and release scope

- **This portable edition (1.0.2):** eleven regression tests passed against the packaged editor. Repeated text or pictures no longer appear unique just because some shapes have duplicate internal names; unrelated, genuinely unique pairs can still be matched. The suite also covers explicit Morph chains, shared layouts, mode isolation, and opt-in RTL text preservation. [Source and reproducible tests](https://github.com/OfirGavish/copilot-skills/tree/67364a1a7373235ae39d7baedbff38f5bab7e97c/.github/skills/powerpoint-transitions-portable).
- **Cowork and Microsoft Scout:** the author tested the [1.0.1 portable ZIP](https://github.com/OfirGavish/copilot-skills/raw/162d0f004b1e16159ab541474f2a30cdca9b8444/packages/powerpoint-transitions-portable.zip) in both hosts and confirmed it worked.
- **Copilot Studio:** the recorded live Preview test used the predecessor editor. A Studio run with this exact portable ZIP has not been confirmed.
