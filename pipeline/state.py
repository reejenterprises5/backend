#!/usr/bin/env python3
"""Inspect or update an episode's state.

    python3 pipeline/state.py EP show
    python3 pipeline/state.py EP step voiceover running|done|failed
    python3 pipeline/state.py EP approve outline|script|voice_preview|final_watch [--note "..."]
    python3 pipeline/state.py EP choose thumbnail thumbnail-a.png   # record an owner decision (not a gate)
    python3 pipeline/state.py EP require script        # exit 1 unless the gate is approved
    python3 pipeline/state.py EP log "message"
"""
import argparse
import json
import sys

from common import GATES, STEPS, episode_dir, load_state, log_event, now, save_state


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("show")
    s = sub.add_parser("step"); s.add_argument("name", choices=STEPS); s.add_argument("status", choices=["pending", "running", "done", "failed", "skipped"])
    a_ = sub.add_parser("approve"); a_.add_argument("gate", choices=list(GATES)); a_.add_argument("--note", default="")
    c = sub.add_parser("choose"); c.add_argument("key"); c.add_argument("value")
    r = sub.add_parser("require"); r.add_argument("gate", choices=list(GATES))
    l = sub.add_parser("log"); l.add_argument("msg")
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
    elif a.cmd == "choose":
        st.setdefault("choices", {})[a.key] = {"value": a.value, "at": now()}
        save_state(ep, st)
        log_event(ep, f"owner choice recorded: {a.key} = {a.value}")
    elif a.cmd == "require":
        if not st.get("approvals", {}).get(a.gate):
            sys.exit(f"BLOCKED: owner has not approved '{a.gate}' yet")
        print(f"ok: {a.gate} approved")
    elif a.cmd == "log":
        log_event(ep, a.msg)


if __name__ == "__main__":
    main()
