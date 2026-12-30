#!/usr/bin/env python3
"""Assemble a dialogue-led cut with strictly sequential, non-overlapping turns."""
import json
import pathlib
import subprocess

root = pathlib.Path(__file__).resolve().parents[2]
dialogue = json.loads((root / "runtime/project/dialogue.json").read_text(encoding="utf-8"))
video = root / "runtime/project/visual_preview.mp4"
sfx = root / "runtime/output/supercollider_sfx.wav"
droot = root / "runtime/output/dialogue"
out = root / "runtime/output/cherry_blossom_romance_final.mp4"
GAP = 0.42
for p in (video, sfx):
    if not p.is_file():
        raise SystemExit(f"Required input missing: {p}")

def duration(path):
    value = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=nw=1:nk=1", str(path)
    ], text=True).strip()
    return float(value)

# Probe each complete voice clip and schedule the next speaker only after
# the previous clip has ended, with a short conversational breathing gap.
clips = []
cursor = 0.35
for i, item in enumerate(dialogue, 1):
    wav = droot / f"{i:02d}_scene{item['scene']:02d}_{item['speaker']}.wav"
    if not wav.is_file():
        raise SystemExit(f"Dialogue WAV missing: {wav}")
    length = duration(wav)
    clips.append((wav, cursor, length, item))
    cursor += length + GAP
total = cursor + 0.25

inputs = ["-i", str(video), "-stream_loop", "-1", "-i", str(sfx)]
filters = [
    f"[0:v]setpts=PTS*({total:.6f}/36.0),fps=24,format=yuv420p[vout]",
    f"[1:a]atrim=0:{total:.3f},asetpts=PTS-STARTPTS,volume=0.12[sfx]"
]
labels = ["[sfx]"]
for n, (wav, start, length, item) in enumerate(clips, 1):
    inputs += ["-i", str(wav)]
    ms = round(start * 1000)
    filters.append(
        f"[{n+1}:a]asetpts=PTS-STARTPTS,highpass=f=90,"
        f"loudnorm=I=-18:TP=-2:LRA=7,adelay={ms}|{ms}[d{n}]"
    )
    labels.append(f"[d{n}]")
filters.append(
    "".join(labels) +
    f"amix=inputs={len(labels)}:duration=longest:dropout_transition=0,"
    f"alimiter=limit=0.92,atrim=0:{total:.3f}[aout]"
)
cmd = ["ffmpeg", "-y"] + inputs + [
    "-filter_complex", ";".join(filters),
    "-map", "[vout]", "-map", "[aout]",
    "-c:v", "libx264", "-preset", "medium", "-crf", "19",
    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
    "-t", f"{total:.3f}", str(out)
]
subprocess.run(cmd, check=True)
actual = duration(out)
if abs(actual - total) > 0.75:
    raise SystemExit(f"Duration validation failed: expected {total:.2f}s, got {actual:.2f}s")
print(f"Sequential dialogue turns: {len(clips)}")
print(f"Inter-turn gap: {GAP:.2f}s; calculated timeline: {total:.2f}s")
print(f"FINAL_VIDEO={out}")
