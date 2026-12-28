# GyanMotion Studio — Kannada Explainer Reels

A reusable workflow, skill, interactive 9:16 HTML5 Canvas storyboard preview, and automated MP4 renderer for **GyanMotion Studio** vertical Kannada explainer Reels.

## Featured Episode: Shivanasamudra (1902)
> *"The Waterfall That Lit Up Asia"* — How the Kaveri River powered Kolar Gold Fields across 147 km in 1902 and switched on Bengaluru's first electric streetlights in 1905.

- **Preview:** [`preview/shivanasamudra_reel_preview.html`](preview/shivanasamudra_reel_preview.html)
- **Final Video:** [`assets/gyanmotion_shivanasamudra_FINAL.mp4`](assets/gyanmotion_shivanasamudra_FINAL.mp4) (720×1280, 30 fps, 01:15.8, H.264 + `-16 LUFS` AAC)
- **Voiceover Audio:** [`assets/voiceover_shivanasamudra.mp3`](assets/voiceover_shivanasamudra.mp3) (ElevenLabs Kannada narration)
- **Reusable Skill:** [`SKILL.md`](SKILL.md)

## Quick Start (Re-render MP4)

```bash
# Ubuntu / Debian dependencies
sudo apt-get update && sudo apt-get install -y ffmpeg fonts-lohit-knda fonts-noto-core
pip install playwright

# Render synced MP4
python3 scripts/export_final_mp4.py \
  --html preview/shivanasamudra_reel_preview.html \
  --vo assets/voiceover_shivanasamudra.mp3 \
  --out assets/gyanmotion_shivanasamudra_FINAL.mp4
```

## Repo Structure

```text
gyanmotion-kannada-reels/
├── SKILL.md                                  # Reusable agent skill definition
├── README.md
├── preview/
│   └── shivanasamudra_reel_preview.html      # Interactive 9:16 Canvas storyboard
├── scripts/
│   └── export_final_mp4.py                   # Playwright + ffmpeg MP4 exporter
└── assets/
    ├── gyanmotion_shivanasamudra_FINAL.mp4   # Final synced 720x1280 Reel
    └── voiceover_shivanasamudra.mp3          # ElevenLabs Kannada voiceover
```
