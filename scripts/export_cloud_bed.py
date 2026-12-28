import base64
import math
import struct
import subprocess
import wave
from pathlib import Path
from playwright.sync_api import sync_playwright

ARTIFACT_DIR = Path("/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/b6a46d94-21c7-4c5e-8b54-cda5ca612445")
HTML_PATH = ARTIFACT_DIR / "cloud_bed_reel_preview.html"
SCRATCH_DIR = ARTIFACT_DIR / "scratch"
VO_MP3 = SCRATCH_DIR / "voiceover_cloud_bed.mp3"
SFX_WAV = SCRATCH_DIR / "sfx_cloud_bed.wav"
OUT_MP4 = ARTIFACT_DIR / "gyanmotion_cloud_bed_FINAL.mp4"

FPS = 30
DURATION = 86.6
TOTAL_FRAMES = int(round(FPS * DURATION))
SAMPLE_RATE = 44100

SCENE_CUES = [
    (0.0, 261.63, 392.0, 0.35),
    (6.6, 329.63, 428.0, 0.28),
    (13.4, 293.66, 367.0, 0.30),
    (20.4, 196.0, 245.0, 0.32),
    (29.2, 392.0, 523.25, 0.34),
    (41.5, 440.0, 554.0, 0.32),
    (48.2, 523.25, 659.25, 0.38),
    (58.2, 587.33, 739.99, 0.30),
    (66.8, 659.25, 880.0, 0.42),
]

def generate_sfx_wav(path: Path):
    total_samples = int(DURATION * SAMPLE_RATE)
    samples = [0.0] * total_samples

    # Gentle warm ambient bed underneath the narration
    for i in range(total_samples):
        t = i / SAMPLE_RATE
        pad = 0.010 * math.sin(2 * math.pi * 110.0 * t) + 0.007 * math.sin(2 * math.pi * 164.81 * t)
        env = min(1.0, t / 1.5, max(0.0, (DURATION - t) / 2.2))
        samples[i] += pad * env

    # Subtle transition chimes synced to each scene cut
    for start, f0, f1, dur in SCENE_CUES:
        start_idx = int(start * SAMPLE_RATE)
        n = int(dur * SAMPLE_RATE)
        for j in range(n):
            idx = start_idx + j
            if idx >= total_samples:
                break
            p = j / n
            freq = f0 * ((f1 / f0) ** p)
            env = math.sin(math.pi * p) * (1.0 - 0.5 * p)
            samples[idx] += 0.07 * env * math.sin(2 * math.pi * freq * (j / SAMPLE_RATE))

    with wave.open(str(path), "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        frames = bytearray()
        for s in samples:
            val = max(-1.0, min(1.0, s))
            frames.extend(struct.pack("<h", int(val * 32767)))
        wf.writeframes(frames)

def main():
    print(f"Generating synced SFX track: {SFX_WAV}")
    generate_sfx_wav(SFX_WAV)

    ffmpeg_cmd = [
        "ffmpeg", "-y",
        "-f", "image2pipe",
        "-vcodec", "png",
        "-r", str(FPS),
        "-i", "-",
        "-i", str(VO_MP3),
        "-i", str(SFX_WAV),
        "-filter_complex",
        f"[1:a]aresample=44100,volume=1.15,apad=whole_dur={DURATION}[vo];"
        "[2:a]volume=0.85[sfx];"
        "[vo][sfx]amix=inputs=2:duration=longest:dropout_transition=2,loudnorm=I=-16:TP=-1.5:LRA=11[aout]",
        "-map", "0:v",
        "-map", "[aout]",
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "22",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "192k",
        "-t", str(DURATION),
        "-movflags", "+faststart",
        str(OUT_MP4),
    ]

    print("Starting ffmpeg encoder...")
    proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(
                executable_path="/usr/bin/google-chrome",
                headless=True,
                args=["--no-sandbox", "--disable-gpu-sandbox"],
            )
            page = browser.new_page(viewport={"width": 800, "height": 900})
            page.goto(f"file://{HTML_PATH}", wait_until="load")

            page.evaluate("""() => {
                canvas.width = 720;
                canvas.height = 1280;
                ctx.setTransform(2, 0, 0, 2, 0, 0);
                subtitleMode = 'both';
                renderFrame(0);
            }""")

            print(f"Rendering {TOTAL_FRAMES} frames at {FPS} fps (720x1280)...")
            for frame_idx in range(TOTAL_FRAMES):
                t = frame_idx / FPS
                data_url = page.evaluate(f"""() => {{
                    currentTime = {t:.4f};
                    renderFrame({t:.4f});
                    return canvas.toDataURL('image/png');
                }}""")
                b64 = data_url.split(",", 1)[1]
                proc.stdin.write(base64.b64decode(b64))
                if frame_idx % 300 == 0 or frame_idx == TOTAL_FRAMES - 1:
                    print(f"  Frame {frame_idx + 1}/{TOTAL_FRAMES} ({t:.1f}s)")

            browser.close()
    finally:
        if proc.stdin:
            proc.stdin.close()
        stderr = proc.stderr.read().decode("utf-8", errors="ignore")
        ret = proc.wait()
        if ret != 0:
            print("ffmpeg failed:", stderr[-1500:])
            raise RuntimeError(f"ffmpeg exited with code {ret}")

    size_mb = OUT_MP4.stat().st_size / (1024 * 1024)
    print(f"Done! Exported {OUT_MP4} ({size_mb:.2f} MB)")

if __name__ == "__main__":
    main()
