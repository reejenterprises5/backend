#!/usr/bin/env python3
"""Inspect or update an episode's state.

    python3 pipeline/state.py EP show
    python3 pipeline/state.py EP step voiceover running|done|failed
    python3 pipeline/state.py EP approve outline|script|voice_preview|final_watch --note "<owner's exact reply>"
    python3 pipeline/state.py EP require script        # exit 1 unless the gate is approved
    python3 pipeline/state.py EP log "message"
    python3 pipeline/state.py EP set vertical true|false   # 9:16 Short flag (final_check, assemble, length guard)
"""
import argparse
import json
import sys

from common import GATES, STEPS, episode_dir, load_state, log_event, now, save_state

# project settings `set` may change (never approvals/steps: those have their own commands)
SETTABLE = {"vertical": "bool", "target_minutes": "float"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("show")
    s = sub.add_parser("step"); s.add_argument("name", choices=STEPS); s.add_argument("status", choices=["pending", "running", "done", "failed", "skipped"])
    a_ = sub.add_parser("approve"); a_.add_argument("gate", choices=list(GATES)); a_.add_argument("--note", default="")
    r = sub.add_parser("require"); r.add_argument("gate", choices=list(GATES))
    l = sub.add_parser("log"); l.add_argument("msg")
    se = sub.add_parser("set"); se.add_argument("key", choices=SETTABLE); se.add_argument("value")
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
        log_event(ep, f"owner approved {a.gate}" + (f": {a.note!r}" if a.note else ""))
        if not a.note.strip():  # Ep 4 #8 / Ep 8 #4: every Ep 8 note was empty
            print(f'WARN no --note: re-run with --note "<owner\'s exact reply>" so their words stay with the episode',
                  file=sys.stderr)
    elif a.cmd == "require":
        if not st.get("approvals", {}).get(a.gate):
            sys.exit(f"BLOCKED: owner has not approved '{a.gate}' yet")
        print(f"ok: {a.gate} approved")
    elif a.cmd == "log":
        log_event(ep, a.msg)
    elif a.cmd == "set":
        if SETTABLE[a.key] == "bool":
            v = a.value.strip().lower()
            if v not in ("true", "false", "yes", "no", "1", "0"):
                sys.exit(f"{a.key} needs true or false")
            val = v in ("true", "yes", "1")
        else:
            val = float(a.value)
        st[a.key] = val
        save_state(ep, st)
        log_event(ep, f"set {a.key} = {val}")
        print(f"{a.key} = {val}")


if __name__ == "__main__":
    main()
