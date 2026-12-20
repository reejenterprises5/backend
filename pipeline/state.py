#!/usr/bin/env python3
"""Inspect or update an episode's state.

    python3 pipeline/state.py EP show
    python3 pipeline/state.py EP step voiceover running|done|failed
    python3 pipeline/state.py EP approve outline|script|voice_preview|final_watch [--note "..."]
    python3 pipeline/state.py EP require script        # exit 1 unless the gate is approved
    python3 pipeline/state.py EP log "message"
    python3 pipeline/state.py EP log --wait "ElevenLabs download retry"   # a non-gate wait starts
          (logged as "WAIT: ..."; the next log line ends it - lets retrospectives explain gaps)
    python3 pipeline/state.py EP format short_vertical|long_horizontal   # frame format (default long)
"""
import argparse
import json
import sys

from common import FORMATS, GATES, STEPS, episode_dir, load_state, log_event, now, save_state


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("show")
    s = sub.add_parser("step"); s.add_argument("name", choices=STEPS); s.add_argument("status", choices=["pending", "running", "done", "failed", "skipped"])
    a_ = sub.add_parser("approve"); a_.add_argument("gate", choices=list(GATES)); a_.add_argument("--note", default="")
    r = sub.add_parser("require"); r.add_argument("gate", choices=list(GATES))
    l = sub.add_parser("log"); l.add_argument("msg"); l.add_argument("--wait", action="store_true", help="mark a non-gate wait (worker restart, download, permission prompt)")
    f = sub.add_parser("format"); f.add_argument("name", choices=list(FORMATS))
    a = ap.parse_args()

    ep = episode_dir(a.episode)
    st = load_state(ep)
    if a.cmd == "show":
        print(json.dumps({k: v for k, v in st.items() if k != "log"}, indent=2))
        for e in st.get("log", [])[-10:]:
            print(f"  {e['t']}  {e['msg']}")
    elif a.cmd == "step":
        st["steps"][a.name] = a.status
        if a.status == "running":
            st["step"] = a.name
        save_state(ep, st)
        log_event(ep, f"step {a.name} -> {a.status}")
    elif a.cmd == "approve":
        st["approvals"][a.gate] = {"at": now(), "note": a.note}
        save_state(ep, st)
        log_event(ep, f"owner approved {a.gate}")
    elif a.cmd == "require":
        if not st.get("approvals", {}).get(a.gate):
            sys.exit(f"BLOCKED: owner has not approved '{a.gate}' yet")
        print(f"ok: {a.gate} approved")
    elif a.cmd == "log":
        log_event(ep, ("WAIT: " if a.wait else "") + a.msg)
    elif a.cmd == "format":
        st["format"] = a.name
        save_state(ep, st)
        log_event(ep, f"format -> {a.name}")


if __name__ == "__main__":
    main()
