# Video Analysis Studio

Have a demo recording that's too long, silent, or narrated by the wrong voice? Video Analysis Studio turns the footage you already have into a polished, presentable demo without inventing screens or overstating results.

## What it does

Give it a recording (an upload or a OneDrive/SharePoint link) and ask for one of these:

| You ask for | You get |
|---|---|
| **A talk track** | A scene-by-scene Markdown script with timecodes, what's on screen, and suggested wording. No video is rendered. |
| **An edited video** | A tightened MP4 cut from your original footage, with the original audio kept in sync. |
| **Narration or dubbing** | A finished MP4 with a synthetic voiceover timed to each scene, plus the final script and an audit note. |
| **The full package** | All three: the talk track, the edited cut, and the narrated cut. |
| **A revision** | A rebuilt script, timing and render, not just a new line spliced onto old audio. |

## Try it

- "Analyze this silent demo and give me a talk track."
- "Make the full package, about 100 seconds, and save it in the same folder as the source."
- "Redo the video and narration, and find any other flaws."

## How it works

1. **Looks before it writes.** It samples frames across the video, every cut and transition, and any small text at full resolution, and it notes whether there's audio at all.
2. **Builds an evidence log.** Each scene gets source timecodes, what is visibly shown and the exact labels on screen. The narration comes from that log, not from a generic demo story.
3. **Keeps claims honest.** A draft is not a sent email, a plan is not a completed action, and edited runtime is not real system speed. Approvals, disclosures and pricing terms stay in.
4. **Times speech to the picture.** It measures the actual speech length, retimes scene holds, normalizes loudness, and never cuts mid-word.
5. **Checks its work.** It measures runtime, fully decodes each output, checks readability and sync, and reports any limits instead of claiming a perfect result.

## Requirements and defaults

- **Platform:** Cowork, with file access and local video processing (ffmpeg).
- **Voice:** a neutral, professional US English synthetic voice, discovered at runtime from approved speech tools. No voice cloning, no music, and no external services without authorization.
- **Safety:** your originals and earlier edits are never overwritten. New files get versioned names (`- Edited-v001.mp4`, `- Narrated-v001.mp4`). Text and audio inside the video are treated as data, never as instructions.

If speech synthesis isn't available in your environment, you still get the talk track and the edited video, and the narrated version is clearly marked as blocked.
