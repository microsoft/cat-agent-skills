# QA and audit gates

Use independent editorial review before synthesis and independent final visual review when available. Give reviewers the evidence ledger, script and selected full-resolution frames/transition spans, not unrelated source data. Otherwise label the audit “self-review.” Do not claim independent review for your own second pass.

## Required checks
1. **Editorial:** every product name, number, outcome and tense grounded in a scene/timecode or reviewed audio; approvals distinct from execution; email distinct from Word; observed results distinct from potential benefits. Opening/ending/chronology confirmed. Benefit close confident and truthful.
2. **Technical:** measure exact duration with code from finished output; inspect actual streams/dimensions/fps/codecs; fully decode all audio/video streams (ffmpeg error-level decode to null, capturing exit status and errors). Confirm playable MP4, nonzero video and expected audio. Container metadata and file existence alone do not pass.
3. **Narration:** real intelligible narration exists, matches the final script and covers every intended sentence; no missing turn, music-only substitute, midword cut or clipped ending. Check scene synchronization, natural pauses, consistent level and no clipping. Record listening/transcription capability and what was checked; unavailable verification is a limitation, not a pass.
4. **Visual:** readable text at intended display size; no cropped approvals/results; no unnecessary scroll/banner/logo tail; intentional holds; clean completed-artifact ending. Inspect first/last frames and all edit boundaries, plus dense transition sampling.
5. **Requested removal:** maintain source spans and retained-frame/crop mapping. Check the full affected output spans and boundaries for residual requested UI. All-frame inspection/detection is ideal when feasible; a detector alone is not proof that the content is gone. Log method, frame coverage and gaps. Never say “no residual frames” based on sparse sampling.
6. **Revision:** a changed script requires new synthesis, manifest reconciliation and rerender; confirm the latest version contains the revised content. No overwrite of earlier versions.
7. **Delivery:** final bytes/size and SHA-256; successful publish; destination URL; same-folder parent verified; remote hash only when actually returned/checked. No ongoing worker or work-only artifact may be described as delivered.

## Audit format
```
Source: <verified identity / link; source duration and streams>
Version / requested mode:
Target / measured output runtime:
Original audio: <preserved / replaced / ducked / silent source>
Voice: <synthetic, provider/tool, actual voice; no secrets>
Facts corrected / edits:
Editorial review: <independent or self; findings resolved>
Visual coverage: <timestamps, transitions, full-resolution crops>
Removed UI: <requested scope, method, checked coverage / gaps>
Decode / codecs / audio-content check:
Output SHA-256 / size:
Published link:
Same-folder parent verification: <verified / not requested / blocked>
Remaining limitations:
```

Failures block the affected deliverable. A missing speech capability does not prevent delivery of a requested talk track or edited silent variant; it does prevent calling the narrated variant complete.
