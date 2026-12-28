import argparse
import base64
import math
import struct
import subprocess
import tempfile
import wave
from pathlib import Path
from playwright.sync_api import sync_playwright

FPS = 30
SAMPLE_RATE = 44100

DEFAULT_SCENE_CUES = [
    (0.0, 220.0, 484.0, 0.35),
    (6.0, 330.0, 429.0, 0.28),
    (14.0, 196.0, 254.0, 0.30),
    (22.2, 140.0, 182.0, 0.32),
    (29.4, 440.0, 572.0, 0.30),
    (40.0, 523.25, 680.0, 0.35),
    (44.5, 587.33, 763.0, 0.38),
    (56.0, 493.88, 642.0, 0.32),
    (65.2, 659.25, 880.0, 0.42),
]


def generate_sfx_wav(path: Path, duration: float, scene_cues=DEFAULT_SCENE_CUES):
    total_samples = int(duration * SAMPLE_RATE)
    samples = [0.0] * total_samples

    # Subtle warm ambient bed underneath the narration
    for i in range(total_samples):
        t = i / SAMPLE_RATE
        pad = 0.011 * math.sin(2 * math.pi * 110.0 * t) + 0.008 * math.sin(2 * math.pi * 164.81 * t)
        env = min(1.0, t / 1.5, max(0.0, (duration - t) / 2.2))
        samples[i] += pad * env

    # Subtle transition chimes synced to each scene cut
    for start, f0, f1, dur in scene_cues:
        start_idx = int(start * SAMPLE_RATE)
        n = int(dur * SAMPLE_RATE)
        for j in range(n):
            idx = start_idx + j
            if idx >= total_samples:
                break
            p = j / n
            freq = f0 * ((f1 / f0) ** p)
            env = math.sin(math.pi * p) * (1.0 - 0.5 * p)
            samples[idx] += 0.075 * env * math.sin(2 * math.pi * freq * (j / SAMPLE_RATE))

    with wave.open(str(path), "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        frames = bytearray()
        for s in samples:
            val = max(-1.0, min(1.0, s))
            frames.extend(struct.pack("<h", int(val * 32767)))
        wf.writeframes(frames)


def export_reel(html_path: Path, vo_path: Path, out_mp4: Path, duration: float = 75.8, chrome_path: str = "/usr/bin/google-chrome"):
    total_frames = int(round(FPS * duration))
    out_mp4.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmp:
        sfx_wav = Path(tmp) / "sfx_synced.wav"
        print(f"Generating synced SFX track ({duration:.1f}s)...")
        generate_sfx_wav(sfx_wav, duration)

        ffmpeg_cmd = [
            "ffmpeg", "-y",
            "-f", "image2pipe",
            "-vcodec", "png",
            "-r", str(FPS),
            "-i", "-",
            "-i", str(vo_path),
            "-i", str(sfx_wav),
            "-filter_complex",
            f"[1:a]aresample=44100,volume=1.15,apad=whole_dur={duration}[vo];"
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
            "-t", str(duration),
            "-movflags", "+faststart",
            str(out_mp4),
        ]

        print("Starting ffmpeg encoder...")
        proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)

        try:
            with sync_playwright() as p:
                launch_opts = {"headless": True, "args": ["--no-sandbox", "--disable-gpu-sandbox"]}
                if Path(chrome_path).exists():
                    launch_opts["executable_path"] = chrome_path
                browser = p.chromium.launch(**launch_opts)
                page = browser.new_page(viewport={"width": 800, "height": 900})
                page.goto(f"file://{html_path.resolve()}", wait_until="load")

                # Scale canvas natively to 720x1280 HD (2x the 360x640 logical space)
                page.evaluate("""() => {
                    canvas.width = 720;
                    canvas.height = 1280;
                    ctx.setTransform(2, 0, 0, 2, 0, 0);
                    subtitleMode = 'both';
                    renderFrame(0);
                }""")

                print(f"Rendering {total_frames} frames at {FPS} fps (720x1280)...")
                for frame_idx in range(total_frames):
                    t = frame_idx / FPS
                    data_url = page.evaluate(f"""() => {{
                        currentTime = {t:.4f};
                        renderFrame({t:.4f});
                        return canvas.toDataURL('image/png');
                    }}""")
                    b64 = data_url.split(",", 1)[1]
                    proc.stdin.write(base64.b64decode(b64))
                    if frame_idx % 300 == 0 or frame_idx == total_frames - 1:
                        print(f"  Frame {frame_idx + 1}/{total_frames} ({t:.1f}s)")

                browser.close()
        finally:
            if proc.stdin:
                proc.stdin.close()
            stderr = proc.stderr.read().decode("utf-8", errors="ignore")
            ret = proc.wait()
            if ret != 0:
                print("ffmpeg failed:", stderr[-1500:])
                raise RuntimeError(f"ffmpeg exited with code {ret}")

    size_mb = out_mp4.stat().st_size / (1024 * 1024)
    print(f"Done! Exported {out_mp4} ({size_mb:.2f} MB)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Export GyanMotion Studio 9:16 HTML5 Canvas Reel to MP4")
    parser.add_argument("--html", type=Path, default=Path("preview/shivanasamudra_reel_preview.html"))
    parser.add_argument("--vo", type=Path, default=Path("assets/voiceover_shivanasamudra.mp3"))
    parser.add_argument("--out", type=Path, default=Path("assets/gyanmotion_shivanasamudra_FINAL.mp4"))
    parser.add_argument("--duration", type=float, default=75.8)
    args = parser.parse_args()
    export_reel(args.html, args.vo, args.out, args.duration)
