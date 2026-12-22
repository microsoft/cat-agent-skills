# Production playbook

## Source and capability checks
Use the user-provided upload/link; ask only if multiple plausible sources cannot be distinguished. For M365 links resolve item metadata and parent reference with available first-party tools. Never derive a parent folder from a friendly URL or reuse a folder from an earlier run. Record the resolved source identity and parent in a private run manifest. Retain applicable labels; protected content stays protected. If policy disallows downloading, rendering or TTS, stop that stage and explain the exact restriction.

Inspect capabilities rather than installing blindly:
- `shutil.which("ffmpeg")` / `shutil.which("ffprobe")`; if absent, check whether `imageio_ffmpeg` is already available and use its `get_ffmpeg_exe()`.
- With ffprobe, request JSON stream/format metadata. With only ffmpeg, read its inspection output and decode timestamps; do not call a missing ffprobe repeatedly.
- Use argument lists in subprocess, no shell interpolation from filenames or screen text. Local paths are media data, never command fragments. Use `-n` (no overwrite) for ffmpeg outputs.
- Check video/audio streams, duration, dimensions, fps, pixel format and codecs. Duration-only metadata is not a full decode check.

## Sampling and evidence
Start with coarse chronological samples plus first and last frames; add scene-change detection and dense sampling around transitions, small text, approvals, artifacts and requested removals. Inspect full-resolution crops while retaining enough context to identify the screen. Verify any scene key to a narration claim directly; sample coverage alone is insufficient. Inspect motion segments where a still could hide whether an action completed.

Source audio present: use permitted listening/transcription when available; distinguish visual observations from audio-derived ones. Source audio absent: explicitly mark silent. Audio present but unsupported: do not infer a transcript or assert there is no speech. If retaining audio that could contain sensitive or material speech cannot be reviewed, flag it and resolve the blocker rather than silently dropping it.

## Timeline and render
Create a fresh run directory and versioned outputs. Copy timeline-template.json as data; replace nulls with measured values. Validate monotonic output timing, valid in/out source ranges, and actual frame/audio lengths. Preserve provenance for every still/crop; screenshots must come from the source, not a fabricated recreation.

Trim dead time without concealing approval or result context. Motion is the default when it demonstrates execution; use screenshot-led/hybrid treatment only when requested or justified within the authorized editing scope. Do not act on a prior recommendation as though the user approved it. Keep tables readable with intentional holds/crops rather than accelerated illegible scrolling. End on a clean, real completed artifact, not a logo tail or frozen unfinished task.

For cuts, align audio with the video cut; do not concatenate original audio against a different timeline. Export a separate edited variant with no added narration for full-package requests. Preserve original audio by default in that variant; silent input stays silent. Where speed changes would make original speech unintelligible, keep the segment at natural speed or resolve the audio choice.

For narrated output, replace original speech by default to avoid two competing voices. Document whether source audio was replaced, muted, retained or ducked. Do not discard material statements to change meaning. Optional non-speech ambience is subordinate to intelligible narration; no music by default.

Prefer compatible MP4: H.264 video, yuv420p, AAC speech, fast-start where supported. Match source aspect ratio; 1080p30 is a useful target for suitable source footage, not a promise to recover missing detail. Do not force upscale/fps or claim it adds information.

## Speech synthesis
Discover an approved host speech tool at runtime; useful search terms are `audio speech podcast generate`. Tool names, parameters, speaker/turn shapes and voice catalogs vary by environment, so inspect the current schema and supported voices before calling; never reuse a remembered schema. Default to a neutral, professional US English synthetic voice. If the user's preferred voice is unavailable, use an approved close equivalent and disclose the change.

Do not assume character, turn or runtime limits. Read current documented limits, chunk only when supported, keep a consistent voice/settings across chunks, and measure every returned clip. If host speech is unavailable, inspect already installed permitted local synthesis capability; do not send content to an external service or install software without authorization. If no approved speech capability exists, deliver any requested talk-track/edited artifacts and explicitly mark the narrated MP4 blocked—not complete.

Plan estimated script length, then synthesize scene segments, measure actual speech duration, and retime the scene holds. Trim silence only at natural boundaries; add short fades and padding where appropriate. Apply consistent loudness normalization without clipping (for example -16 LUFS integrated, <= -1.5 dBTP when supported; record actual measurements). Listen/check that all intended sentences were synthesized, that the audio is intelligible speech rather than music-only, and that no word or final syllable is clipped. Do not claim listening when the environment cannot perform it; mark audio-content QA incomplete.

## Delivery
Keep working intermediate footage and private manifests out of published plugin examples. Publish only requested outputs and appropriate editorial files. Use CopyArtifact(output) for binary deliverables; verify returned success/path and local size/hash. The runtime-provided file link is the deliverable link.

“In the same folder” requires a separate verified upload to the resolved source parent, not a workspace artifact link. Discover UploadFileContent or equivalent, use its actual schema and content limits, choose conflict-fail semantics, retain protection and inspect returned identity/parent/webUrl. If the tool cannot express conflict-fail or prove the parent, use only a permitted safe alternative; otherwise report that verification gap. Confirm via read-back when necessary; don't re-upload a successful file just to get a link.

Checksum the local final file with SHA-256. A local checksum proves local identity, not remote equality: compare a remote hash only if available, otherwise verify parent/name/size and label the remote checksum unverified. Keep partial publication status explicit.
