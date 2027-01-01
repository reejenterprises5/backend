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
import re
import sys
import time

from common import episode_dir, find_voice_sample, load_script, log_event, voice_config, voice_path


class KokoroEngine:
    def __init__(self, cfg, a):
        import numpy as np  # noqa: F401
        from kokoro_onnx import Kokoro
        d = os.path.expanduser(cfg["model_dir"])
        model, voices = os.path.join(d, "kokoro-v1.0.onnx"), os.path.join(d, "voices-v1.0.bin")
        if not (os.path.exists(model) and os.path.exists(voices)):
            sys.exit(f"Kokoro model files missing in {d} - run pipeline/setup_env.sh")
        self.k = Kokoro(model, voices)
        self.voice = a.voice or cfg["voice"]
        self.speed = a.speed or cfg["speed"]
        self.lang = cfg.get("lang", "en-us")
        self.names = {}  # {"Labienus": "IPA"} from EP/pronunciation.json
        self.settings = {"engine": "kokoro", "voice": self.voice, "speed": self.speed, "lang": self.lang}

    def phonemes(self, text):
        """Phonemes for text with the episode's pronunciation.json applied, or None if no listed name occurs."""
        names = {n: ipa for n, ipa in self.names.items() if re.search(rf"\b{re.escape(n)}\b", text)}
        if not names:
            return None
        tok = self.k.tokenizer
        ph = tok.phonemize(text, self.lang)
        plain = str.maketrans("", "", "ˈˌ")
        for n, ipa in names.items():
            # the engine moves stress marks in context, so match the name ignoring them
            pat = "[ˈˌ]*" + "[ˈˌ]*".join(re.escape(c) for c in tok.phonemize(n, self.lang).translate(plain))
            ph, hits = re.subn(pat, ipa, ph)
            want = len(re.findall(rf"\b{re.escape(n)}\b", text))
            if hits != want:
                sys.exit(f"pronunciation.json: replaced {n} {hits}x, expected {want}x in: {ph}")
        return ph

    def say(self, text, out):
        import soundfile as sf
        ph = self.phonemes(text)
        samples, sr = self.k.create(ph or text, voice=self.voice, speed=self.speed, lang=self.lang,
                                    is_phonemes=ph is not None)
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
    ap.add_argument("--seed", type=int, help="chatterbox only")
    ap.add_argument("--exaggeration", type=float, help="chatterbox only")
    ap.add_argument("--sample", help="chatterbox only: voice sample path")
    a = ap.parse_args()

    ep = episode_dir(a.episode)
    script = load_script(ep)
    cfg = voice_config()
    engine_name = a.engine or cfg["engine"]

    todo = [p for p in script["paragraphs"]
            if (a.only is None or p["id"] in a.only)
            and (a.force or a.only or not voice_path(ep, p["id"]).exists())]
    if not todo:
        print("nothing to do"); return

    engine = (KokoroEngine if engine_name == "kokoro" else ChatterboxEngine)(cfg[engine_name], a)
    names_path = ep / "pronunciation.json"
    if names_path.exists() and engine_name == "kokoro":
        engine.names = json.loads(names_path.read_text())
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
        print(f"[{i}/{len(todo)}] {p['id']} done  ({el / i:.1f}s/line, ~{el / i * (len(todo) - i) / 60:.0f} min left)", flush=True)
    log_event(ep, f"generate_voice: {len(todo)} lines, {engine.settings}")


if __name__ == "__main__":
    main()
