---
name: gyanmotion-kannada-reel
description: End-to-end workflow for creating stylized 9:16 vertical Kannada explainer Reels for GyanMotion Studio — covering topic selection, fact-checking, ElevenLabs voiceover scripting, timestamp syncing, interactive HTML5 Canvas storyboard preview, and 720x1280 30fps MP4 rendering with Playwright, ffmpeg, and Noto Sans Kannada.
---

# GyanMotion Studio — Kannada 9:16 Explainer Reel Workflow

Use this skill whenever the user wants to create a new vertical 9:16 animated explainer Reel in the **GyanMotion Studio** style (similar to the Shivanasamudra 1902 and Kudremukh slurry pipeline Reels).

## Channel Defaults
- **Brand / Watermark:** `GyanMotion Studio` (top-left pill + end-screen `GM` circle badge)
- **Format:** 9:16 vertical (`720x1280` render from `360x640` logical Canvas scaled 2x)
- **Frame Rate:** `30 fps`, H.264 (`libx264`, `yuv420p`, `-movflags +faststart`), AAC audio (`192k`, normalized to `-16 LUFS`)
- **Fonts:** `Noto Sans Kannada` (Regular & Bold) + system sans-serif fallback (`fonts-noto-core`, `fonts-lohit-knda`)
- **Target Length:** 60–76 seconds across 9 fast-paced scenes

## Narrative Arc (9 Scenes)
1. **Hook (0–6s):** Curiosity-gap opening tying a surprising engineering/history fact to Karnataka/India.
2. **Setting & Scale:** Year, map relief zoom, pin pulse, and key physical stat (height/distance).
3. **Problem / Conflict:** Why conventional transport/power failed, ending with an open viewer question (*"ನೀವಾಗಿದ್ರೆ ಏನ್ ಮಾಡ್ತಿದ್ರಿ?"*).
4. **Ingenious Solution (Part 1):** The surprising human/engineering effort.
5. **Engineering & Live Counter:** Animated cutaway + **synced numeric counter** (always verify the visual counter matches the spoken narration — zero mismatch!).
6. **Scale / Record:** Regional map arc showing `#1` milestone.
7. **The Twist:** Surprising second-act turn (e.g., surplus power lighting Bengaluru in 1905).
8. **Legacy / Then vs. Now:** Clean split comparing the closed/past trigger vs. what still stands today.
9. **CTA:** Regional share prompt (*"Mandya • KGF • Bengaluru"* style) + `GyanMotion Studio` follow pill + confetti burst.

## Step-by-Step Procedure
1. **Fact-check before scripting** — verify dates, distances, elevation, and historical claims.
2. **Write the bilingual script & ElevenLabs prompt** — Kannada VO + English translation + kinetic keywords + ElevenLabs settings (`Eleven v3` / `Multilingual v2`, stability `40–50%`, similarity `75–80%`, style `25–35%`, speed `1.05x–1.12x`).
3. **Build the interactive 9:16 HTML5 Canvas preview** (`preview/<topic>_reel_preview.html`) with Play/Pause, speed control, timeline scrubber, KN/EN/Both toggle, and Web Audio SFX preview.
4. **Sync to the real ElevenLabs voiceover** — probe duration with `ffprobe`, inspect exact sentence-boundary timestamps, update `TOTAL_DURATION` and `SCENES` in the HTML.
5. **Export the final MP4** using `scripts/export_final_mp4.py` with Playwright + headless Chrome + `ffmpeg` (`libx264` + `loudnorm`).
