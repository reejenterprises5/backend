#!/usr/bin/env python3
"""Delete everything used to MAKE an episode; keep only the final version.

Kept:     episodes/<ep>/final/   (videos, captions, chapters, script, metadata)
          episodes/<ep>/state.json (small history record)
          REUSABLE material (owner rule 2026-12-05: never delete anything
          that other videos or channels might need): assets/ (photos,
          drawings, credits), outline, script, fact-check, script.json,
          scenes.json and every small text/spec/code file (*.md, *.json,
          *.txt, *.srt, *.py, *.sh) ANYWHERE in the episode, including
          inside work/ (Ep 8 lost work/make_scenes.py when work/ was
          removed whole).
Deleted:  the other files in work/ and the episode root (voice clips,
          scene renders, frames, narration, previews: bulky generated
          media), then any folders left empty.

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
import subprocess
import sys

from common import EPISODES, REPO, episode_dir, load_json, load_state, log_event, now, save_state

KEEP = {"final", "state.json", "assets"}
# small, reusable text/code: outline, script, fact-check, scene specs, helper scripts (kept at any depth)
KEEP_SUFFIXES = {".md", ".json", ".txt", ".srt", ".py", ".sh"}


def kept_file(p):
    return p.suffix.lower() in KEEP_SUFFIXES


def plan(ep):
    """Files to delete and text/code files to keep, outside final/, state.json and assets/.
    Folders are never removed whole: each file inside is judged on its own."""
    delete, keep_text = [], []
    for p in sorted(ep.iterdir()):
        if p.name in KEEP:
            continue
        files = [p] if (p.is_symlink() or not p.is_dir()) else \
            sorted(f for f in p.rglob("*") if f.is_symlink() or not f.is_dir())
        for f in files:
            (keep_text if kept_file(f) else delete).append(f)
    return delete, keep_text
REQUIRED_FINAL = ["episode.mp4", "captions.srt", "chapters.txt"]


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

    targets, keep_text = plan(ep)
    fsize = lambda p: 0 if p.is_symlink() else p.stat().st_size  # noqa: E731
    freed = sum(fsize(p) for p in targets)
    groups = {}  # top-level item -> [files, bytes]
    for p in targets:
        rel = p.relative_to(ep)
        g = groups.setdefault(rel.parts[0] + ("/" if len(rel.parts) > 1 else ""), [0, 0])
        g[0] += 1; g[1] += fsize(p)
    print(f"Episode: {ep.name}")
    print("KEEP:  final/ ->", ", ".join(sorted(f.name for f in final.iterdir())) if final.exists() else "(none)")
    for p in keep_text:
        print(f"KEEP   {p.relative_to(ep)}  (text/code)")
    for name, (n, b) in groups.items():
        print(f"DELETE {name}  ({n} media file{'s' if n != 1 else ''}, {b / 1e6:.1f} MB)" if name.endswith("/")
              else f"DELETE {name}  ({b / 1e6:.1f} MB)")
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
        p.unlink()
    for top in {p.relative_to(ep).parts[0] for p in targets}:  # prune folders left empty, deepest first
        d = ep / top
        if d.is_dir() and not d.is_symlink():
            for sub in sorted((x for x in d.rglob("*") if x.is_dir() and not x.is_symlink()),
                              key=lambda x: len(x.parts), reverse=True) + [d]:
                if not any(sub.iterdir()):
                    sub.rmdir()
    state = load_state(ep)
    state["steps"]["cleaned"] = "done"
    state["cleaned"] = {"at": now(), "freed_mb": round(freed / 1e6, 1),
                        "deleted": [f"{k} ({v[0]} files)" if k.endswith("/") else k for k, v in groups.items()],
                        "kept_text": [str(p.relative_to(ep)) for p in keep_text]}
    save_state(ep, state)
    log_event(ep, f"cleanup: deleted {len(targets)} media files, kept {len(keep_text)} text/code files, "
                  f"freed {freed / 1e6:.1f} MB")
    print("Deleted. Final version and reusable material (assets, scripts, specs, helper code) remain.")


if __name__ == "__main__":
    main()
