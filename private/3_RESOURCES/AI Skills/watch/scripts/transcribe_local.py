#!/usr/bin/env python3
"""Transcribe audio on this machine with Cohere Transcribe 2 Nano.

Run with the watch venv's python: transcribe_local.py <audio.wav>
Prints one "[start-end] text" line per sentence, times in seconds.
"""
from __future__ import annotations

import sys

MODEL_ID = "CohereLabs/cohere-transcribe-2.0-nano"
BATCH = 16       # 35 s chunks per GPU pass; keeps memory flat on long videos
MAX_PAUSE = 0.8  # seconds of silence that start a new line


def lines(words: list[dict]) -> list[tuple[float, float, str]]:
    """Group timed words into lines at sentence ends and pauses."""
    groups: list[list[dict]] = []
    for word in words:
        prev = groups[-1][-1] if groups else None
        if (prev is None or prev["text"][-1] in ".?!"
                or word["timestamp"][0] - prev["timestamp"][1] > MAX_PAUSE):
            groups.append([])
        groups[-1].append(word)
    return [(g[0]["timestamp"][0], g[-1]["timestamp"][1], " ".join(w["text"] for w in g))
            for g in groups]


def transcribe(path: str) -> list[dict]:
    import torch
    from transformers import AutoModelForSpeechSeq2Seq, AutoProcessor

    processor = AutoProcessor.from_pretrained(MODEL_ID)
    model = AutoModelForSpeechSeq2Seq.from_pretrained(MODEL_ID, device_map="auto")
    # language=None: the model detects it
    inputs = processor.apply_transcription_request(path, language=None)
    chunk_index = inputs.pop("audio_chunk_index")

    texts, logits = [], []
    for i in range(0, len(inputs["attention_mask"]), BATCH):
        batch = {k: v[i:i + BATCH].to(model.device) for k, v in inputs.items()}
        batch["input_features"] = batch["input_features"].to(model.dtype)
        out = model.generate(**batch, return_alignment_logits=True)
        texts += processor.decode(out.sequences, skip_special_tokens=True)
        logits.append(out.alignment_logits)
    merged = type(logits[0])(**{
        k: torch.cat([part[k].cpu() for part in logits]) for k in logits[0].keys()
    })
    return processor.align_word_timestamps(
        texts, merged, inputs["attention_mask"], language=None, audio_chunk_index=chunk_index,
    )[0]["chunks"]


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: transcribe_local.py <audio-file>")
    result = lines(transcribe(sys.argv[1]))
    if not result:
        print("[watch] no speech found", file=sys.stderr)
    for start, end, text in result:
        print(f"[{start:.1f}-{end:.1f}] {text}")
