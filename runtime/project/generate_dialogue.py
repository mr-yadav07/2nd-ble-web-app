#!/usr/bin/env python3
"""Generate stable, separately voiced Hindi WAVs using the verified Supertonic ONNX CLI."""
import json, pathlib, shutil, subprocess, sys
root = pathlib.Path(__file__).resolve().parents[2]
dialogue = json.loads((root / "runtime/project/dialogue.json").read_text(encoding="utf-8"))
py_dir = root / "runtime/supertonic/py"
out = root / "runtime/output/dialogue"
tmp = root / "runtime/output/tts_tmp"
out.mkdir(parents=True, exist_ok=True)
for p in out.glob("*.wav"): p.unlink()
for i, item in enumerate(dialogue, 1):
    if tmp.exists(): shutil.rmtree(tmp)
    tmp.mkdir(parents=True)
    cmd = [sys.executable, "example_onnx.py", "--n-test", "1",
           "--save-dir", str(tmp),
           "--voice-style", f"../assets/voice_styles/{item['style']}.json",
           "--text", item["text"], "--lang", "hi"]
    subprocess.run(cmd, cwd=py_dir, check=True)
    generated = list(tmp.glob("*.wav"))
    if len(generated) != 1:
        raise SystemExit(f"Turn {i}: expected exactly one WAV, got {len(generated)}")
    target = out / f"{i:02d}_scene{item['scene']:02d}_{item['speaker']}.wav"
    shutil.move(str(generated[0]), target)
    print(f"OK {target.name}")
print(f"Generated {len(dialogue)} Hindi dialogue clips.")
