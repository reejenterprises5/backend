#!/usr/bin/env python3
"""Inspect or update an episode's state.

    python3 pipeline/state.py EP show
    python3 pipeline/state.py EP step voiceover running|done|failed
    python3 pipeline/state.py EP approve outline|script|voice_preview|final_watch [--note "..."]
    python3 pipeline/state.py EP choose thumbnail thumbnail-a.png   # record an owner decision (not a gate)
    python3 pipeline/state.py EP require script        # exit 1 unless the gate is approved
    python3 pipeline/state.py EP log "message"
    python3 pipeline/state.py EP note "outline v1 shown"   # timeline note for the retrospective (owner time, redirects)
    python3 pipeline/state.py EP step assembly failed --reason "LFS pointer intro.mp4"   # failures keep their reason

`step delivered done` prints the commit hash, branch and push status so the delivery report can be verified.
Notes to use at the outline gate: "outline v1 shown", "owner direction received: ...", "outline v2 shown".
"""
import subprocess
import argparse
import json
import sys

from common import GATES, REPO, STEPS, episode_dir, load_state, log_event, now, save_state


def _git(*args):
    r = subprocess.run(["git", "-C", str(REPO), *args], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def delivery_info() -> str:
    """Commit, branch and push status of the checkout, for the delivery report (Ep8: the report was one word)."""
    commit, branch = _git("rev-parse", "--short", "HEAD"), _git("rev-parse", "--abbrev-ref", "HEAD")
    upstream = _git("rev-parse", "--abbrev-ref", "@{upstream}")
    if upstream:
        ahead = _git("rev-list", "--count", f"{upstream}..HEAD")
        push = "pushed (in sync with %s)" % upstream if ahead == "0" else f"NOT PUSHED: {ahead} commit(s) ahead of {upstream}"
    else:
        push = "NO UPSTREAM: not pushed"
    dirty = _git("status", "--porcelain")
    return (f"delivered: commit {commit} on branch {branch}; {push}"
            + ("; WARNING working tree has uncommitted changes" if dirty else ""))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("show")
    s = sub.add_parser("step"); s.add_argument("name", choices=STEPS); s.add_argument("status", choices=["pending", "running", "done", "failed", "skipped"]); s.add_argument("--reason", default="")
    a_ = sub.add_parser("approve"); a_.add_argument("gate", choices=list(GATES)); a_.add_argument("--note", default="")
    c = sub.add_parser("choose"); c.add_argument("key"); c.add_argument("value")
    r = sub.add_parser("require"); r.add_argument("gate", choices=list(GATES))
    l = sub.add_parser("log"); l.add_argument("msg")
    n = sub.add_parser("note"); n.add_argument("msg")
    a = ap.parse_args()

    ep = episode_dir(a.episode)
    st = load_state(ep)
    if a.cmd == "show":
        print(json.dumps({k: v for k, v in st.items() if k != "log"}, indent=2))
        for e in st.get("log", [])[-10:]:
            print(f"  {e['t']}  {e['msg']}")
    elif a.cmd == "step":
        prev = st["steps"].get(a.name)
        st["steps"][a.name] = a.status
        extra = ""
        if a.status == "running":
            st["step"] = a.name
            starts = st.setdefault("attempts", {})
            starts[a.name] = starts.get(a.name, 0) + 1
            if starts[a.name] > 1:
                extra = f" (attempt {starts[a.name]}; previous status: {prev})"
        if a.reason:
            extra += f" - reason: {a.reason}"
        elif a.status == "failed":
            extra += " - reason: (none given; use --reason next time)"
        save_state(ep, st)
        log_event(ep, f"step {a.name} -> {a.status}{extra}")
        if a.name == "delivered" and a.status == "done":
            print(delivery_info())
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
    elif a.cmd == "note":
        log_event(ep, "NOTE: " + a.msg)


if __name__ == "__main__":
    main()
