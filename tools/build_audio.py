#!/usr/bin/env python3
"""Generate audio/<slug>_{w,d,s,o}.mp3 for every entry in words.txt.

Incremental: existing clips are skipped. Use --force to rebuild everything,
or --word WORD (repeatable) to rebuild just those words (e.g. after changing `say`).

Needs: pip install sherpa-onnx numpy; ffmpeg (with libmp3lame) on PATH;
the Piper voice extracted in tools/models/ (see README).
"""
import argparse
import subprocess
import sys
from pathlib import Path

import numpy as np
import sherpa_onnx

from wordlist import AUDIO, KINDS, clip_texts, parse, slug

MODEL_DIR = Path(__file__).resolve().parent / "models" / "vits-piper-en_US-lessac-medium"
SPEED = 0.9  # a little slower than normal
PAD = 0.08  # seconds of silence kept at each end


def make_tts():
    vits = sherpa_onnx.OfflineTtsVitsModelConfig(
        model=str(MODEL_DIR / "en_US-lessac-medium.onnx"),
        tokens=str(MODEL_DIR / "tokens.txt"),
        data_dir=str(MODEL_DIR / "espeak-ng-data"),
    )
    config = sherpa_onnx.OfflineTtsConfig(
        model=sherpa_onnx.OfflineTtsModelConfig(vits=vits, num_threads=2)
    )
    if not config.validate():
        sys.exit(f"Bad TTS config; is the model in {MODEL_DIR}?")
    return sherpa_onnx.OfflineTts(config)


def trim(samples, rate, threshold=0.01):
    loud = np.nonzero(np.abs(samples) > threshold)[0]
    if len(loud) == 0:
        return samples
    pad = int(PAD * rate)
    return samples[max(0, loud[0] - pad): loud[-1] + pad]


def write_mp3(samples, rate, out):
    data = np.clip(samples, -1, 1).astype(np.float32).tobytes()
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(rate),
         "-ac", "1", "-i", "pipe:", "-ac", "1", "-b:a", "40k", str(out)],
        input=data, check=True,
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true", help="rebuild all clips")
    ap.add_argument("--word", action="append", default=[], help="rebuild clips for this word")
    args = ap.parse_args()
    only = {slug(w) for w in args.word}

    AUDIO.mkdir(exist_ok=True)
    tts = None
    made = 0
    for _, _, e in parse():
        s = slug(e["word"])
        for kind, text in clip_texts(e).items():
            out = AUDIO / f"{s}_{kind}.mp3"
            if out.exists() and not args.force and s not in only:
                continue
            tts = tts or make_tts()
            audio = tts.generate(text, sid=0, speed=SPEED)
            write_mp3(trim(np.array(audio.samples), audio.sample_rate), audio.sample_rate, out)
            made += 1
            print(f"{out.name}: {text}")
    total = sum(f.stat().st_size for f in AUDIO.glob("*.mp3"))
    print(f"Made {made} clips. audio/ is {total / 1e6:.1f} MB.")


if __name__ == "__main__":
    main()
