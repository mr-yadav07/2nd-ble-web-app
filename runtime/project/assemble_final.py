#!/usr/bin/env python3
"""Mix 18 generated Hindi lines + SuperCollider SFX into the visual preview."""
import json, pathlib, subprocess
root = pathlib.Path(__file__).resolve().parents[2]
dialogue = json.loads((root / "runtime/project/dialogue.json").read_text(encoding="utf-8"))
video = root / "runtime/project/visual_preview.mp4"
sfx = root / "runtime/output/supercollider_sfx.wav"
droot = root / "runtime/output/dialogue"
out = root / "runtime/output/cherry_blossom_romance_final.mp4"
for p in (video, sfx):
    if not p.is_file(): raise SystemExit(f"Required input missing: {p}")
inputs = ["-i", str(video), "-i", str(sfx)]
filters = ["[1:a]volume=0.48[sfx]"]
labels = ["[sfx]"]
for i, item in enumerate(dialogue, 1):
    wav = droot / f"{i:02d}_scene{item['scene']:02d}_{item['speaker']}.wav"
    if not wav.is_file(): raise SystemExit(f"Dialogue WAV missing: {wav}")
    inputs += ["-i", str(wav)]
    offset = (item["scene"] - 1) * 4000 + (250 if (i-1) % 2 == 0 else 2050)
    label = f"d{i}"
    filters.append(f"[{i+1}:a]adelay={offset}|{offset},volume=1.0[{label}]")
    labels.append(f"[{label}]")
filters.append("".join(labels) + f"amix=inputs={len(labels)}:duration=first:dropout_transition=1,alimiter=limit=0.92[aout]")
cmd = ["ffmpeg","-y"] + inputs + ["-filter_complex",";".join(filters),
      "-map","0:v:0","-map","[aout]","-c:v","copy","-c:a","aac",
      "-b:a","192k","-t","36",str(out)]
subprocess.run(cmd, check=True)
subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","default=nw=1:nk=1",str(out)],check=True)
print(f"FINAL_VIDEO={out}")
