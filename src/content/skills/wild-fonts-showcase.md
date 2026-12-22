---
name: Wild Fonts Showcase
description: "Generate an electric five-page PDF specimen with four bundled Rubik Filtered fonts, or download the included default showcase."
agentDescription: "Use when the user asks for a wild, experimental, or Rubik Filtered font showcase PDF, a typography specimen, or the bundled default font sampler. Generate an original five-page PDF with four bundled display fonts offline."
platforms: [Copilot Studio]
category: productivity
tags: [pdf, typography, design, fonts]
author: Adi Leibowitz
authorUrl: "https://github.com/adilei"
authorGithub: adilei
version: 1.0.0
bundle: bundles/wild-fonts-showcase.zip
licenseName: MIT
licenseFile: LICENSE
noticeFile: NOTICE
---
# Generate a wild-fonts PDF

1. Use the Python code-execution tool to locate this skill's actual resource
   directory. Resolve `scripts/render_showcase.py` relative to this `SKILL.md`,
   not the current working directory. Resources may be read-only; never write
   generated files beside the skill. Do not fetch fonts, install packages, or
   substitute system fonts.
2. Distinguish the requested outcome:
   - **Generate**, **create**, or **customize**: execute the renderer to create a
     fresh PDF. With no customization, use its defaults without asking questions.
   - **Show the included sample**: copy `assets/wild-fonts-default.pdf` to the
     tool's writable output directory and return it, explicitly labeled as the
     bundled sample, not a newly generated file.
3. Optional input is a cover headline: 1-36 printable ASCII characters, with at
   least one letter or digit. The default is `TYPE GOES OFF SCRIPT`. Preserve
   requested text except for uppercasing and whitespace normalization. If input
   is longer or uses unsupported characters, ask for a supported replacement;
   never silently delete characters or transliterate. Do not promise Hebrew,
   RTL, emoji, or arbitrary-language layout just because a font has glyphs.
4. Execute the bundled script through Python, using a fresh writable output path
   provided by the code-execution environment. When shell execution is not
   available, use `runpy.run_path` to load it and call the returned function:

   ```python
   import runpy
   renderer = runpy.run_path(str(skill_root / "scripts" / "render_showcase.py"))
   result = renderer["render_showcase"](output_pdf, headline="TYPE GOES OFF SCRIPT")
   print(result)
   ```

   Here `skill_root` is the discovered resource directory, and `output_pdf` is a
   `pathlib.Path` in the tool's writable, downloadable output directory. Set
   `sys.dont_write_bytecode = True` before importing resources if needed.
5. Require a successful result containing `pages: 5`, all four font names, and a
   nonzero byte count. The renderer verifies bundled font hashes, supported
   glyphs, and licenses before writing. If a Python PDF reader is available,
   inspect the five pages and embedded TrueType fonts; if a preview tool is
   available, inspect the pages for clipping and illegibility. Do not describe
   visual checks that were not performed.
6. Return the actual downloadable PDF attachment with a short summary naming
   Rubik Glitch, Rubik Wet Paint, Rubik Beastly, and Rubik Puddles. Mention that
   these are decorative display fonts, not a recommendation for body text.
   Preserve `NOTICE` and every `OFL.txt` when handing off font files or the
   reusable skill; do not describe the font binaries as MIT-licensed.
7. If code execution, ReportLab, any resource, or downloadable output is
   unavailable, state the specific failure. Do not claim fresh generation or
   invent a download link. Offer the bundled default PDF only if it can actually
   be copied and attached, and label that fallback clearly.
