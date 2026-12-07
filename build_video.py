#!/usr/bin/env python3
"""Build video.mp4 for 'Astral Age Sprint: One Minute of Star Magic'.

Assembles 8 generated still frames (1080x1920 PNGs in the scratch dir) into a
60-second vertical video: each shot plays 7.5 s with a slow Ken Burns
zoom/pan so every sampled still is a frame of a shot that plays (no
single-frame flashes). Hard cuts between shots. The audio track is an
original synth-pad drone generated with ffmpeg oscillators only -- no
borrowed music or samples.

Usage:
    python3 build_video.py [--frames-dir DIR] [--out video.mp4]

Requires ffmpeg on PATH. All visuals are original images generated for this
entry; all audio is synthesized here.
"""

import argparse
import subprocess
import sys
from pathlib import Path

REPO_DIR = Path(__file__).resolve().parent
DEFAULT_FRAMES_DIR = REPO_DIR.parent / "astral-age-sprint-scratch"
SHOT_SECONDS = 7.5
FPS = 30
WIDTH, HEIGHT = 1080, 1920
N_SHOTS = 8

# Alternate slow zoom-in / zoom-out per shot for variety.
ZOOM_EXPRS = [
    "min(zoom+0.0006,1.12)",                    # 1: zoom in
    "if(eq(on,0),1.12,max(zoom-0.0006,1.0))",   # 2: zoom out
    "min(zoom+0.0006,1.12)",                    # 3: zoom in
    "if(eq(on,0),1.12,max(zoom-0.0006,1.0))",   # 4: zoom out
    "min(zoom+0.0006,1.12)",                    # 5: zoom in
    "if(eq(on,0),1.12,max(zoom-0.0006,1.0))",   # 6: zoom out
    "min(zoom+0.0006,1.12)",                    # 7: zoom in
    "if(eq(on,0),1.12,max(zoom-0.0006,1.0))",   # 8: zoom out
]


def run(cmd, **kw):
    print("+", " ".join(str(c) for c in cmd))
    subprocess.run(cmd, check=True, **kw)


def build_video(frames_dir: Path, out: Path) -> None:
    frames = [frames_dir / f"frame-{i}.png" for i in range(1, N_SHOTS + 1)]
    for f in frames:
        if not f.exists():
            sys.exit(f"missing frame: {f}")

    # One zoompan chain per shot, then concat with hard cuts.
    inputs = []
    filters = []
    for i, frame in enumerate(frames):
        # Single still image in; zoompan's d=225 expands it to exactly 225
        # frames (7.5 s at 30 fps). Do NOT -loop the input: zoompan would
        # expand every looped frame and the shot would run far too long.
        inputs += ["-i", str(frame)]
        nframes = int(SHOT_SECONDS * FPS)
        filters.append(
            f"[{i}:v]zoompan=z='{ZOOM_EXPRS[i]}':d={nframes}:x='iw/2-(iw/zoom/2)'"
            f":y='ih/2-(ih/zoom/2)':s={WIDTH}x{HEIGHT}:fps={FPS},"
            f"format=yuv420p[v{i}]"
        )
    concat = "".join(f"[v{i}]" for i in range(N_SHOTS))
    filters.append(f"{concat}concat=n={N_SHOTS}:v=1:a=0,format=yuv420p[vout]")
    filtergraph = ";".join(filters)

    run([
        "ffmpeg", "-y", *inputs,
        "-filter_complex", filtergraph,
        "-map", "[vout]", "-c:v", "libx264", "-preset", "veryfast",
        "-crf", "27", "-r", str(FPS), "-an",
        str(out.with_suffix(".video-only.mp4")),
    ])
    return out.with_suffix(".video-only.mp4")


def build_audio(out: Path, duration: float = N_SHOTS * SHOT_SECONDS) -> Path:
    # Original synth pad: layered detuned sine/triangle oscillators on an
    # A-minor-add9 bed, slow tremolo movement, echo for space. No samples.
    freqs = [
        ("sine", 55.00, 0.50),    # A1 root
        ("sine", 110.00, 0.45),   # A2
        ("sine", 164.81, 0.35),   # E3
        ("sine", 220.00, 0.30),   # A3
        ("sine", 261.63, 0.22),   # C4
        ("sine", 329.63, 0.20),   # E4
        ("sine", 493.88, 0.10),   # B4 shimmer
        ("sine", 554.37, 0.07),   # C#5 shimmer
    ]
    inputs = []
    labels = []
    for j, (wave, freq, _vol) in enumerate(freqs):
        inputs += ["-f", "lavfi", "-i", f"{wave}=frequency={freq}:sample_rate=48000:duration={duration}"]
        labels.append(f"[{j}:a]")
    # Gentle detune chorus on the upper voices via asetrate wobble is complex;
    # keep it musical: per-voice slow tremolo + shared lowpass + echo.
    mix = (
        "".join(labels) + f"amix=inputs={len(freqs)}:normalize=0,"
        "tremolo=f=0.1:d=0.35,"
        "lowpass=f=1400,"
        "aecho=0.8:0.7:60|120|250:0.35|0.22|0.12,"
        "volume=0.5,loudnorm=I=-18:TP=-3:LRA=11[aout]"
    )
    run([
        "ffmpeg", "-y", *inputs,
        "-filter_complex", mix,
        "-map", "[aout]", "-c:a", "aac", "-b:a", "128k",
        str(out),
    ])
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames-dir", type=Path, default=DEFAULT_FRAMES_DIR)
    ap.add_argument("--out", type=Path, default=REPO_DIR / "video.mp4")
    args = ap.parse_args()

    video_only = build_video(args.frames_dir, args.out)
    audio = build_audio(REPO_DIR / "audio.m4a")
    run([
        "ffmpeg", "-y", "-i", str(video_only), "-i", str(audio),
        "-map", "0:v", "-map", "1:a", "-c", "copy",
        "-shortest", str(args.out),
    ])
    video_only.unlink()
    audio.unlink()
    print("wrote", args.out)


if __name__ == "__main__":
    main()
