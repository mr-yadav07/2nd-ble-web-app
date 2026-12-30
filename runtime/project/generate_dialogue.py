#!/usr/bin/env python3
"""Drive the verified Supertonic ONNX example for all 18 Hindi dialogue turns."""
import json, pathlib, subprocess, sys
root = pathlib.Path(__file__).resolve().parents[2]
dialogue = json.loads((root / "runtime/project/dialogue.json").read_text(encoding="utf-8"))
py_dir = root / "runtime/supertonic/py"
out = root / "runtime/output/dialogue"
out.mkdir(parents=True, exist_ok=True)
args = [sys.executable, "example_onnx.py", "--n-test", "1", "--batch",
        "--save-dir", str(out),
        "--voice-style"]
args += [f"../assets/voice_styles/{item['style']}.json" for item in dialogue]
args += ["--text"] + [item["text"] for item in dialogue]
args += ["--lang"] + ["hi"] * len(dialogue)
subprocess.run(args, cwd=py_dir, check=True)
wav_files = sorted(out.glob("*.wav"))
if len(wav_files) != len(dialogue):
    raise SystemExit(f"Expected {len(dialogue)} dialogue WAVs, found {len(wav_files)}")
# Map output files in CLI argument order to stable scene/turn filenames.
for i, (item, source) in enumerate(zip(dialogue, wav_files), 1):
    target = out / f"{i:02d}_scene{item['scene']:02d}_{item['speaker']}.wav"
    if source != target:
        source.replace(target)
    print(f"OK {target.name}")
