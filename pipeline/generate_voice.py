#!/usr/bin/env python3
"""Step 3: voice every paragraph, one WAV per paragraph (work/voice/pNNN.wav).

Engine and settings come from channel/voice/config.json. Default: Kokoro,
voice "af_heart", speed 0.85 - the AI voice from Episode 1, which the owner
prefers over their cloned voice. Chatterbox (cloned voice) is still available
with --engine chatterbox, but only use it if the owner asks.

    python3 pipeline/generate_voice.py EP                         # all missing lines
    python3 pipeline/generate_voice.py EP --only p004 p017 --speed 0.82   # retake lines
    python3 pipeline/generate_voice.py EP --force                 # redo everything

HEAVY JOB: run through pipeline/heavy.sh so only one heavy job uses the CPU.
"""
import argparse
import json
import os
import sys
import time

from common import (episode_dir, episode_voice, find_voice_sample, load_script, log_event, save_json, voice_config,
                    voice_label, voice_path, voices_in_folder)


class KokoroEngine:
    def __init__(self, cfg, a):
        import numpy as np  # noqa: F401
        from kokoro_onnx import Kokoro
        d = os.path.expanduser(cfg["model_dir"])
        model, voices = os.path.join(d, "kokoro-v1.0.onnx"), os.path.join(d, "voices-v1.0.bin")
        if not (os.path.exists(model) and os.path.exists(voices)):
            sys.exit(f"Kokoro model files missing in {d} - run pipeline/setup_env.sh")
        self.k = Kokoro(model, voices)
        self.voice = a.active["voice"]   # channel default < episodes/EP/voice.json < --voice/--speed
        self.speed = a.active["speed"]
        self.lang = cfg.get("lang", "en-us")
        self.settings = {"engine": "kokoro", "voice": self.voice, "speed": self.speed, "lang": self.lang}

    def say(self, text, out):
        import soundfile as sf
        samples, sr = self.k.create(text, voice=self.voice, speed=self.speed, lang=self.lang)
        sf.write(str(out), samples, sr, subtype="PCM_16")


class ChatterboxEngine:
    def __init__(self, cfg, a):
        import torch
        from chatterbox.tts import ChatterboxTTS
        self.torch = torch
        torch.set_num_threads(4)
        self.sample = a.sample or find_voice_sample()
        if not self.sample:
            sys.exit("Chatterbox needs a voice sample in channel/voice/")
        self.model = ChatterboxTTS.from_pretrained(device="cuda" if torch.cuda.is_available() else "cpu")
        self.exaggeration = a.exaggeration or cfg["exaggeration"]
        self.cfg_weight, self.temperature, self.seed = cfg["cfg_weight"], cfg["temperature"], a.seed
        self.settings = {"engine": "chatterbox", "exaggeration": self.exaggeration, "cfg_weight": self.cfg_weight,
                         "temperature": self.temperature, "seed": a.seed, "sample": str(self.sample)}

    def say(self, text, out):
        import torchaudio as ta
        if self.seed is not None:
            self.torch.manual_seed(self.seed)
        wav = self.model.generate(text, audio_prompt_path=str(self.sample), exaggeration=self.exaggeration,
                                  cfg_weight=self.cfg_weight, temperature=self.temperature)
        ta.save(str(out), wav, self.model.sr)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--only", nargs="*", help="paragraph ids to (re)generate")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--engine", choices=["kokoro", "chatterbox"])
    ap.add_argument("--voice", help="kokoro voice id (default from config: af_heart)")
    ap.add_argument("--speed", type=float, help="kokoro speed (default from config: 0.85)")
    ap.add_argument("--save-voice", action="store_true",
                    help="write --voice/--speed to episodes/EP/voice.json so every later step uses them")
    ap.add_argument("--clear-old", action="store_true",
                    help="delete clips of a different voice in work/voice (needed after a voice change)")
    ap.add_argument("--seed", type=int, help="chatterbox only")
    ap.add_argument("--exaggeration", type=float, help="chatterbox only")
    ap.add_argument("--sample", help="chatterbox only: voice sample path")
    a = ap.parse_args()

    ep = episode_dir(a.episode)
    script = load_script(ep)
    cfg = voice_config()
    engine_name = a.engine or cfg["engine"]
    if a.save_voice:
        if not (a.voice or a.speed):
            sys.exit("--save-voice needs --voice and/or --speed")
        old = episode_voice(ep)
        save_json(ep / "voice.json", {"voice": a.voice or old["voice"], "speed": a.speed or old["speed"]})
    a.active = episode_voice(ep, a.voice, a.speed)
    print("voice:", voice_label(a.active) if engine_name == "kokoro" else engine_name, flush=True)

    todo = [p for p in script["paragraphs"]
            if (a.only is None or p["id"] in a.only)
            and (a.force or a.only or not voice_path(ep, p["id"]).exists())]

    # Guard: never mix two voices in one episode (Ep6: a retake without flags silently made af_heart lines).
    new_voice = a.active["voice"] if engine_name == "kokoro" else "chatterbox"
    redo = {p["id"] for p in todo}
    foreign = {pid: v for pid, v in voices_in_folder(ep).items() if v != new_voice}
    stale = {pid: v for pid, v in foreign.items() if pid not in redo}
    if stale and a.clear_old:
        for pid in stale:
            voice_path(ep, pid).unlink()
        print(f"cleared {len(stale)} clips of other voices; regenerating them too")
        stale_ids = set(stale)
        todo = [p for p in script["paragraphs"] if p["id"] in redo | stale_ids]
    elif stale:
        names = sorted(set(stale.values()))
        sys.exit(f"REFUSED: work/voice has {len(stale)} clips in voice {names} but this run uses '{new_voice}'. "
                 f"Mixing voices in one episode is not allowed. Use the same voice (see episodes/EP/voice.json), "
                 f"or switch the whole episode with --clear-old (regenerates every line).")

    if not todo:
        print("nothing to do"); return

    engine = (KokoroEngine if engine_name == "kokoro" else ChatterboxEngine)(cfg[engine_name], a)
    meta_path = ep / "work" / "voice" / "settings.json"
    meta = json.loads(meta_path.read_text()) if meta_path.exists() else {}
    t0 = time.time()
    for i, p in enumerate(todo, 1):
        out = voice_path(ep, p["id"])
        out.parent.mkdir(parents=True, exist_ok=True)
        engine.say(p["tts_text"], out)
        meta[p["id"]] = engine.settings
        meta_path.write_text(json.dumps(meta, indent=2))
        el = time.time() - t0
        print(f"[{i}/{len(todo)}] {p['id']} done [{engine.settings.get('voice', engine_name)}@{engine.settings.get('speed', '-')}] ({el / i:.1f}s/line, ~{el / i * (len(todo) - i) / 60:.0f} min left)", flush=True)
    log_event(ep, f"generate_voice: {len(todo)} lines, {engine.settings}")


if __name__ == "__main__":
    main()
