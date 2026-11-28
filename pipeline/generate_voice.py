#!/usr/bin/env python3
"""Step 3: voice every paragraph in the owner's cloned voice (Chatterbox).

One WAV per paragraph (work/voice/pNNN.wav) so any single line can be redone.
Defaults are the Episode 1 "version 3" setting: exaggeration 0.8.

    python3 pipeline/generate_voice.py EP                 # all missing paragraphs
    python3 pipeline/generate_voice.py EP --only p004 p017 --seed 7   # redo lines
    python3 pipeline/generate_voice.py EP --force         # redo everything

HEAVY JOB: run through pipeline/heavy.sh so only one heavy job uses the CPU.
"""
import argparse
import json
import sys
import time

from common import VOICE_DEFAULTS, episode_dir, find_voice_sample, load_script, log_event, voice_path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--only", nargs="*", help="paragraph ids to (re)generate")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--seed", type=int, default=None)
    ap.add_argument("--exaggeration", type=float, default=VOICE_DEFAULTS["exaggeration"])
    ap.add_argument("--cfg-weight", type=float, default=VOICE_DEFAULTS["cfg_weight"])
    ap.add_argument("--temperature", type=float, default=VOICE_DEFAULTS["temperature"])
    ap.add_argument("--sample", help="voice sample (default: first file in channel/voice/)")
    a = ap.parse_args()

    ep = episode_dir(a.episode)
    script = load_script(ep)
    sample = a.sample or find_voice_sample()
    if not sample:
        sys.exit("No voice sample in channel/voice/. Record the 20-30 s lively sample first (see setup).")

    todo = [p for p in script["paragraphs"]
            if (a.only is None or p["id"] in a.only)
            and (a.force or a.only or not voice_path(ep, p["id"]).exists())]
    if not todo:
        print("nothing to do"); return

    import torch
    import torchaudio as ta
    from chatterbox.tts import ChatterboxTTS

    torch.set_num_threads(4)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = ChatterboxTTS.from_pretrained(device=device)
    settings = {"exaggeration": a.exaggeration, "cfg_weight": a.cfg_weight, "temperature": a.temperature,
                "seed": a.seed, "sample": str(sample)}
    meta_path = ep / "work" / "voice" / "settings.json"
    meta = json.loads(meta_path.read_text()) if meta_path.exists() else {}

    t0 = time.time()
    for i, p in enumerate(todo, 1):
        if a.seed is not None:
            torch.manual_seed(a.seed)
        wav = model.generate(p["tts_text"], audio_prompt_path=str(sample),
                             exaggeration=a.exaggeration, cfg_weight=a.cfg_weight, temperature=a.temperature)
        out = voice_path(ep, p["id"])
        out.parent.mkdir(parents=True, exist_ok=True)
        ta.save(str(out), wav, model.sr)
        meta[p["id"]] = settings
        meta_path.write_text(json.dumps(meta, indent=2))
        el = time.time() - t0
        print(f"[{i}/{len(todo)}] {p['id']} done  ({el / i:.0f}s/line, ~{el / i * (len(todo) - i) / 60:.0f} min left)", flush=True)
    log_event(ep, f"generate_voice: {len(todo)} lines, exaggeration={a.exaggeration}")


if __name__ == "__main__":
    main()
