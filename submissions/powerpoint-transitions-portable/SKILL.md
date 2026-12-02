---
name: powerpoint-transitions-portable
description: "Create native transitions in an editable PowerPoint file from Cowork, Microsoft Scout, Copilot Studio, or Microsoft 365 Copilot Chat. Use for shared-layout card reflows, automatic or explicitly paired Morph, classic Push/Wipe/Fade, and reduced motion. Offers classic transitions only, matched objects only, or both."
---

# PowerPoint Transitions — Portable

Make the audience's eye land on the right thing as the slide changes. Deliver a new editable `.pptx` when the host can read and return files; otherwise deliver an actionable transition plan. This is for movement **between** slides, not builds or entrance animations on a single slide.

## First: let the user choose

For each new deck task, **before comparing objects, planning effects, or editing**, ask this single-choice question and wait. Use a choice picker if the host offers one, otherwise ask in chat. If the user already explicitly chose one of the modes in this request, acknowledge it and proceed; do not ask twice.

> Which motion style do you want?
> 1. **Classic transitions only** — the original workflow: Fade, Push, Wipe, None, or a deliberately handpicked Morph. No automatic object comparison.
> 2. **Matched objects only** — compare adjacent slides and animate corresponding objects moving, resizing, or rotating. Leave transitions on other slide pairs as they are.
> 3. **Both** — use matched-object Morph wherever objects carry over and move, and classic transitions where there's no useful object match.

Keep that choice for the task, including revisions. Don't silently pick Both. If there is no way to collect a choice, offer the three options without editing. A request to explain or demonstrate the modes is not permission to change a supplied deck. An explicit reduced-motion constraint takes priority.

**Motion intensity.** Default to **full coverage**: in Matched objects or Both, apply Morph on **every** slide advance where shared objects move, resize or rotate — not only on the single strongest pair. Words like "cool", "more", "dynamic", "like Copilot in PowerPoint" confirm full coverage. Scale back to one hero move only when the user asks for subtle/minimal motion, an executive briefing, or reduced motion.

## 1. Read the story before choosing motion

- Start with the actual deck, or an ordered outline if no file is available. If neither is supplied, ask for one. For a new deck, create the slides with the host's normal presentation tools first.
- Identify the moment worth moving: what stays the same, what changes, and where the viewer's attention should land. Use the existing slide order, including hidden slides in numbering. Be careful with custom shows, branches, or hyperlinks that skip the previous slide.
- Default to a speaker advancing on click on new slides. Preserve any existing rehearsal/kiosk timings on edits. Do not add sounds, change the layout, duplicate slides or reorder content just to fit an effect without permission.
- Respect the deck's reading direction: in right-to-left decks (Hebrew, Arabic), forward motion for Push/Wipe travels `right` (new slide enters from the left).
- **Do not rewrite text as part of a motion request.** For a demonstrated mixed-script rendering problem, offer the separate, opt-in `fix-rtl-text` operation below; otherwise leave text runs as authored.

## 2. Choose a motion pattern

| Relationship | Direction for the editor | Starting duration |
|---|---|---|
| **Slides share a stable frame and compatible objects reflow** (e.g. a card changes size and label while the header stays put) | **Morph, automatic matching** (no anchors). Prefer it to a whole-slide Push for a reflow. PowerPoint decides the interpolation; matching names do not guarantee visible movement. Use explicit bindings for a specific confirmed pair when required. | 0.7–0.8 s |
| An overview becomes one detail, or a title element becomes a header element | **Morph / Objects** with explicit `!!` anchors. Pick a recognizable tile, icon, logo, label or image on both slides. In the detail view it grows and moves to its final position. | 0.8–0.9 s |
| Before becomes after in the same frame | **Wipe** across the change. Keep the two layouts registered so the boundary reveals the difference. If the eye must track the same object changing position, use Morph instead. | 0.45 s |
| One process stage gives way to the next **with no shared objects that move** | **Push** along one axis. Follow the actual reading direction of the sequence; reverse only to signal a return. | 0.5 s |
| A new chapter, video/demo slide or conclusion starts, or layouts are unrelated | **Fade** rather than manufacturing a spatial relationship. | 0.35–0.5 s |
| Dense reading or a motion-sensitive audience | **None**. If the user asks for gentle rather than zero motion, use only a brief Fade. Never make motion the only way to understand a change. | None / 0.25 s |

Use one motion pattern for a recurring relationship. Start slide 1 still. In **Both**, decide per slide advance: Morph wherever the comparison finds moving shared objects; classic transitions only where it finds none.

**Moves to try when authoring slide pairs:**

- **Map dive.** The overview contains a product screenshot with a coral pin. The next slide shows a closer crop; place the same pin over the same feature. Match the pins as `!!focus` and Morph for 0.8 s.
- **Poster to nameplate.** Start a chapter with a large wordmark. On the first content slide, move a smaller copy into the corner normally used for the section label. Match the two as `!!chapter` and Morph for 0.7 s. Brand stripes and logos moving from a title layout into the content frame are the same pattern.
- **Card reflow.** Consecutive content slides on the same template with 3, 4 or 5 cards: Morph with automatic matching so the cards stretch, shrink and slide into the new grid while the header stays still.
- **Comparison curtain.** Duplicate a diagram, change only its final state, and leave the scale, labels and frame exactly registered. Wipe across the improvement in 0.45 s. Do not wipe between charts with different axes.

## 3. Compare objects (Matched objects or Both only)

**Locate the installed editor first.** Use `scripts/transitions.py` from this skill's own bundle. If the host needs a writable location, use authorized file tools to copy the original file byte-for-byte. Do not fetch, reconstruct or substitute another edition's script. If unavailable, report the missing resource and use an available native-control or plan-only workflow; don't claim the packaged editor ran.

In an editable deck, start with a **read-only** comparison. `--plan` writes eligible Morph entries to a **new** JSON file; the printed report explains every pair.

```text
python scripts/transitions.py compare input.pptx --plan matched.json
```

Read these report fields per slide pair:

- **`layout_matches`** — candidates with a common unique name, changed geometry, compatible shape profile or image, and a separate stationary frame object. The `frame` field identifies the corroboration. A changed card label is allowed. A default name alone is not enough. When there are no explicit anchors the proposal is a plain Morph; review the backgrounds, objects and reading order before applying it.
- **`matches`** — cross-name pairs proven by a distinctive name, identical embedded picture or identical unique text (for example a label in `TextBox 4` that becomes `TextBox 5`). These get explicit `!!` anchors so PowerPoint pairs them even though their names differ.
- **`review`** and **`nonunique_examples`** — weak, repeated or conflicting signals. A shape with a duplicate internal name cannot be selected by name, but it still counts when deciding whether text or a picture is unique. Skip ambiguous pairs or ask the user to identify them; don't pair two "Next" labels just because other copies lack unique names.

Other rules:

- Scope: top-level shapes, text boxes and embedded pictures with explicit geometry. It skips groups, placeholders, linked pictures, hidden slides, and unsupported transitions. It doesn't recognize an object *inside* a flattened screenshot or synthesize motion paths.
- Remove a pair only if its move would distract (e.g. an unrelated shape that happens to share a default name and jumps across the slide). Use the same `!!name` along a chain; never bind one object to two. The editor does not move or redraw objects to manufacture motion.
- **Matched objects only:** apply only the plan's Morph entries under `--mode objects`; don't add Fade, Push or Wipe elsewhere. If nothing qualifies, say so and leave the deck untouched.
- **Both:** keep every Morph entry from the plan, add classic entries only at the other destinations, and use `--mode both`. A destination has one transition, never Morph and Push together.
- If Python isn't available, compare slide pairs visually and in the Selection Pane using the same evidence and rules. Without access to the actual slides or object metadata, describe *possible* matches as a plan only; do not claim detection.

## 4. Apply on the destination slide

**File + Python available:** use [the portable editor](./scripts/transitions.py) with Python 3.9+ (standard library; no downloads, Office install, or credentials). Work only on an authorized local copy; obtain cloud files through the host's approved file tools.

```text
python scripts/transitions.py inspect input.pptx
python scripts/transitions.py inspect input.pptx --slide 2
python scripts/transitions.py apply input.pptx motion.json output-motion.pptx --mode both
python scripts/transitions.py inspect output-motion.pptx
```

**Only with explicit consent** to change mixed-language text runs across the deck, run `python scripts/transitions.py fix-rtl-text input.pptx rtl-copy.pptx` as a separate step. This works on a new copy, splits eligible Hebrew/Arabic + Latin runs, tags Latin segments `en-US`, and checks logical text in every modified paragraph after serializing it. Fields and interactive runs are not split. Preserve line breaks, punctuation, and wording; confirm rendering in the target viewer if available. Use the approved copy as input for the motion step. This is not a general bidi repair or a guarantee of better playback.

`--mode classic` rejects anchored matches; `--mode objects` accepts only Morph entries; `--mode both` accepts everything. These commands never modify the input.

Write a JSON list with **1-based destination slide numbers in presentation order**; omit slides that should stay untouched. Example (replace the sample slide numbers and names after inspecting the actual deck):

```json
[
  {"slide":2,"effect":"morph","ms":900,"anchors":[{"from":"Title label","to":"Header label","name":"!!label"}]},
  {"slide":3,"effect":"morph","ms":800},
  {"slide":4,"effect":"morph","ms":800},
  {"slide":5,"effect":"fade","ms":400},
  {"slide":6,"effect":"push","direction":"left","ms":500},
  {"slide":7,"effect":"none"}
]
```

- A Morph entry **without** `anchor`/`anchors` delegates pairing to PowerPoint. Use explicit `anchors` or a single `anchor` to bind a confirmed pair, including same-name objects whose motion matters.
- `from` is a shape name on the preceding slide, `to` on the destination. The editor assigns the same unique `!!name` to both on the copy. If the shapes already share a forced name, use `"anchor":"!!signal"`. In a consecutive `anchors` chain, the shared slide's original name and its newly assigned `!!name` are both valid selectors. Each must identify exactly one shape. Keep the same `!!name` across the chain.
- `direction` describes **travel**, not the edge where it starts: `left` means movement toward the left (PowerPoint's *From Right*). `left`, `right`, `up`, `down` are supported for Push and Wipe. `ms` is the transition's duration, **not** time before advancing.
- Use a **new output filename**. Only selected transitions and requested Morph shape names change; existing click/after settings survive. Unsupported files or complex targeted transitions (e.g. with sound) produce an error, not a partial edit. Do not bypass protection; offer the native or plan path instead.

**PowerPoint controls available, but not Python:** save a copy. Select the destination thumbnail, then **Transitions > Morph > Effect Options > Objects** and set **Duration**. Leave pairing to PowerPoint or give a confirmed pair the same unique `!!` name in the **Selection Pane** (e.g. `!!signal`). For reduced motion use **Transitions > None**. Don't select **Apply To All** unless specifically requested.

**No file writer:** return `From > To | audience cue | effect + option | seconds | object/prep | reduced-motion alternative`. Give the exact PowerPoint clicks above. Say **plan only; no deck was edited**. Do not substitute CSS, GIFs, or video for native transitions.

## 5. Verify and deliver

1. Reopen or inspect the **output**, not the input. Verify the destination ordinals, duration, direction, Morph pairs, advance settings, and unaffected slides. Check both endpoints still make sense as static slides.
2. In PowerPoint Slide Show, start on the **preceding** slide and advance. For RTL decks, specifically check that English words inside Hebrew/Arabic lines render correctly in Slide Show; if glyphs still look wrong after `fix-rtl-text`, set that slide's Morph to **Effect Options > Words**, or fall back to Fade on that slide. Did the right objects move, and did attention land on the intended detail? A thumbnail, PDF, or XML inspection cannot verify playback. If you couldn't preview, state what you did verify and give the user that playback check.
3. Return a link to the new deck, the chosen mode and a short per-slide list: which slides Morph, which objects move on each (name them in plain words: "the three cards stretch into five columns"), and which slides got a classic transition and why. Flag fades/cuts used in place of a planned Morph. The editor embeds a Fade fallback for viewers that don't understand Morph; actual playback depends on the viewer.
