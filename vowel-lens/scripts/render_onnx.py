"""Render the exercise plan with local Kokoro v1.0 ONNX model files."""
import argparse
import json
from pathlib import Path
import numpy as np
import onnxruntime as ort
from build_audio import write_pcm, ROOT

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('plan', type=Path)
parser.add_argument('model_dir', type=Path)
args = parser.parse_args()
folder = args.model_dir
vocab = json.loads((folder / 'tokenizer.json').read_text())['model']['vocab']
voice = np.fromfile(folder / 'af_heart.bin', dtype='<f4').reshape(-1,256)
session = ort.InferenceSession(str(folder / 'model_quantized.onnx'), providers=['CPUExecutionProvider'])
dest = ROOT / '.audio-review'
dest.mkdir(exist_ok=True)
plan = json.loads(args.plan.read_text())
for i, (key, ps) in enumerate(plan.items(), 1):
    if Path(key).name != key:
        raise ValueError(key)
    ids = [0, *(vocab[ch] for ch in ps), 0]
    y = session.run(None, dict(input_ids=np.array([ids], dtype=np.int64),
                               style=voice[[len(ps)]], speed=np.ones(1, dtype=np.float32)))[0]
    if not np.isfinite(y).all():
        raise ValueError(key)
    write_pcm(dest / (key + '.wav'), (np.clip(y, -1, 1) * 32767).astype('<i2').tobytes())
    if i % 20 == 0 or i == len(plan):
        print(i, '/', len(plan), flush=True)
