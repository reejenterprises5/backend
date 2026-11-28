---
name: delivery
description: Save and deliver episode files - commit and push each step's outputs to the working branch, store final videos with Git LFS, verify the push, and share files with the owner (GitHub, or Google Drive "Anyone with the link"). Use after every step and at final delivery.
---

# Delivery & saving

## After each step (text only)
```bash
git add EP/state.json EP/*.md EP/*.json
git commit -m "EP: <step> done"
git push -u origin "$(git branch --show-current)"
```
Retry push up to 4 times with backoff on network errors. Never force-push.
`work/` is git-ignored - never commit it.

## Final delivery
```bash
git lfs install --local
git add EP/final/                 # *.mp4 are tracked by LFS via .gitattributes
git commit -m "EP: final deliverables"
git push -u origin "$(git branch --show-current)"
git lfs ls-files | grep EP        # verify videos went to LFS
```
If LFS push is refused, push the text files anyway and tell the manager that
the MP4s need another route (below).

## Getting files to the owner
- In this cloud app, the owner can open files inside the repo folder directly.
- Google Drive: upload, then set sharing to **"Anyone with the link"** - private
  links can't be downloaded (Episode 1 lesson).
- If nothing can be saved remotely: tell the owner to **download now** - session
  files are deleted when the session ends.

## Hand the owner
`final/episode.mp4` (post this), `final/episode-no-subs.mp4`, `final/captions.srt`
(upload as YouTube subtitles), `final/chapters.txt` (paste in description),
`final/metadata.md` if made.
