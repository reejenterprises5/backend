#!/usr/bin/env python3
"""Delete everything used to MAKE an episode; keep only the final version.

Kept:     episodes/<ep>/final/   (videos, captions, chapters, script, metadata)
          episodes/<ep>/state.json (small history record)
          REUSABLE material (owner rule 2026-12-05: never delete anything
          that other videos or channels might need): assets/ (photos,
          drawings, credits), outline, script, fact-check, script.json,
          scenes.json and any other small text/spec files (*.md, *.json).
Deleted:  work/ (voice clips, scene renders, frames, narration) and other
          bulky generated media only.

Never touches anything outside the episode folder, and never touches the
voice sample in channel/voice/.

Safety: refuses unless
  - final/qa-report.json says pass
  - the owner approved the final watch-through (state.json approvals.final_watch)
  - final/ is committed to git (or --allow-uncommitted after the owner
    confirms they downloaded the files)
Dry run by default; pass --yes to actually delete.

    python3 pipeline/cleanup.py EP            # show what would be deleted
    python3 pipeline/cleanup.py EP --yes      # delete
"""
import argparse
import shutil
import subprocess
import sys

from common import EPISODES, REPO, episode_dir, load_json, load_state, log_event, now, save_state

KEEP = {"final", "state.json", "assets"}
KEEP_SUFFIXES = {".md", ".json", ".txt", ".srt"}  # small, reusable text: outline, script, fact-check, scene specs


def kept(p):
    return p.name in KEEP or (p.is_file() and p.suffix.lower() in KEEP_SUFFIXES)
REQUIRED_FINAL = ["episode.mp4", "captions.srt", "chapters.txt"]


def size(p):
    if p.is_file():
        return p.stat().st_size
    return sum(f.stat().st_size for f in p.rglob("*") if f.is_file())


def git_clean(path) -> tuple[bool, str]:
    try:
        rel = path.relative_to(REPO)
        tracked = subprocess.run(["git", "-C", str(REPO), "ls-files", "--", str(rel)], capture_output=True, text=True).stdout
        dirty = subprocess.run(["git", "-C", str(REPO), "status", "--porcelain", "--", str(rel)], capture_output=True, text=True).stdout
        unpushed = subprocess.run(["git", "-C", str(REPO), "log", "--oneline", "@{u}..", "--", str(rel)],
                                  capture_output=True, text=True)
        if not tracked.strip():
            return False, "final/ is not committed to git"
        if dirty.strip():
            return False, "final/ has uncommitted changes"
        if unpushed.returncode != 0:
            return False, "branch has no upstream - push it first"
        if unpushed.stdout.strip():
            return False, "final/ commits are not pushed yet"
        return True, "committed and pushed"
    except Exception as e:  # noqa: BLE001
        return False, f"git check failed: {e}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--yes", action="store_true", help="actually delete (default is a dry run)")
    ap.add_argument("--allow-uncommitted", action="store_true",
                    help="owner confirmed the final files are downloaded/backed up elsewhere")
    a = ap.parse_args()

    ep = episode_dir(a.episode)
    if ep.parent != EPISODES.resolve():
        sys.exit(f"refusing: {ep} is not directly inside {EPISODES}")
    final = ep / "final"
    state = load_state(ep)
    qa = load_json(final / "qa-report.json", {})

    blockers = []
    for f in REQUIRED_FINAL:
        if not (final / f).exists() or (final / f).stat().st_size == 0:
            blockers.append(f"final/{f} missing or empty")
    if not qa.get("pass"):
        blockers.append("final/qa-report.json is missing or not passing")
    if not (state.get("approvals") or {}).get("final_watch"):
        blockers.append("owner has not approved the final watch-through")
    committed, why = git_clean(final)
    if not committed and not a.allow_uncommitted:
        blockers.append(why + " (or rerun with --allow-uncommitted once the owner confirms a backup)")

    targets = [p for p in sorted(ep.iterdir()) if not kept(p)]
    freed = sum(size(p) for p in targets)
    print(f"Episode: {ep.name}")
    print("KEEP:  final/ ->", ", ".join(sorted(f.name for f in final.iterdir())) if final.exists() else "(none)")
    for p in targets:
        print(f"DELETE {p.relative_to(ep)}{'/' if p.is_dir() else ''}  ({size(p) / 1e6:.1f} MB)")
    print(f"Would free {freed / 1e6:.1f} MB")

    if blockers:
        print("\nBLOCKED - nothing deleted:")
        for b in blockers:
            print("  -", b)
        sys.exit(2)
    if not a.yes:
        print("\nDry run only. Re-run with --yes to delete.")
        return

    for p in targets:
        shutil.rmtree(p) if p.is_dir() else p.unlink()
    state = load_state(ep)
    state["steps"]["cleaned"] = "done"
    state["cleaned"] = {"at": now(), "freed_mb": round(freed / 1e6, 1), "deleted": [p.name for p in targets]}
    save_state(ep, state)
    log_event(ep, f"cleanup: deleted {len(targets)} items, freed {freed / 1e6:.1f} MB")
    print("Deleted. Final version and reusable material (assets, scripts, specs) remain.")


if __name__ == "__main__":
    main()
