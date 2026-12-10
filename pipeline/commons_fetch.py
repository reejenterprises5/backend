#!/usr/bin/env python3
"""Fetch a Wikimedia Commons file at a sensible size, with retry/backoff on HTTP 429, and record its licence.

    python3 pipeline/commons_fetch.py "File:Blue_Marble_(remastered).jpg" channel/library/photos/blue_marble.jpg
    python3 pipeline/commons_fetch.py File:X.jpg OUT.jpg --width 2400 --credits channel/library/photos/CREDITS.md
    python3 pipeline/commons_fetch.py --queue            # retry everything left in the "fetch later" queue

- Asks the Commons API (imageinfo + extmetadata) for a thumb URL at --width (default 2400 px; Commons serves
  standard thumb sizes and caches them, so these are far less likely to hit 429 than 3840 px originals; the
  original is used when it is smaller than --width).
- Downloads with backoff on 429/503 (honours Retry-After; waits 10, 20, 40, 80, 160 s by default, --tries).
- Still failing -> the request is added to channel/library/fetch-queue.json ("fetch later") and the tool exits 3.
- On success: checks the file opens with PIL, and appends a row (title, artist, licence, source page, credit line)
  to --credits (default: CREDITS.md next to OUT).
Light job (network only), but it can wait minutes while backing off - run it in the background if needed.
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
QUEUE = Path(__import__("os").environ.get("COMMONS_QUEUE", REPO / "channel" / "library" / "fetch-queue.json"))
API = __import__("os").environ.get("COMMONS_API", "https://commons.wikimedia.org/w/api.php")
UA = "yt-channel-pipeline/1.0 (library fetch helper)"


def _get(url: str, tries: int, base_wait: float) -> bytes:
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code not in (429, 503) or i == tries - 1:
                raise
            ra = e.headers.get("Retry-After", "")
            wait = float(ra) if ra.isdigit() else base_wait * 2 ** i
            print(f"[commons] HTTP {e.code}; retry {i + 1}/{tries - 1} in {wait:.0f}s", file=sys.stderr, flush=True)
            time.sleep(wait)
    raise RuntimeError("unreachable")


def _clean(v: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", str(v or ""))).strip()


def info(title: str, width: int, tries: int, base_wait: float) -> dict:
    title = title if title.startswith("File:") else "File:" + title
    q = urllib.parse.urlencode({"action": "query", "format": "json", "titles": title, "prop": "imageinfo",
                                "iiprop": "url|size|extmetadata", "iiurlwidth": width})
    page = next(iter(json.loads(_get(f"{API}?{q}", tries, base_wait))["query"]["pages"].values()))
    if "imageinfo" not in page:
        sys.exit(f"not found on Commons: {title}")
    ii = page["imageinfo"][0]
    md = {k: _clean(v.get("value", "")) for k, v in ii.get("extmetadata", {}).items()}
    use_thumb = ii.get("thumburl") and ii.get("width", 0) > width
    return {"title": title, "url": ii["thumburl"] if use_thumb else ii["url"], "page": ii.get("descriptionurl", ""),
            "size": f"{ii.get('thumbwidth') if use_thumb else ii.get('width')} px wide (original {ii.get('width')}x{ii.get('height')})",
            "artist": md.get("Artist", ""), "licence": md.get("LicenseShortName", ""), "licence_url": md.get("LicenseUrl", ""),
            "attribution_required": md.get("AttributionRequired", ""), "credit": md.get("Credit", "")}


def credit_line(meta: dict) -> str:
    lic = meta["licence"]
    who = meta["artist"].split("\n")[0][:60]
    if "public domain" in lic.lower() or lic.upper().startswith("PD"):
        return f"Image: {who}" if who else "Image: public domain"
    return f"Image: {who} / {lic}" if who else f"Image: Wikimedia Commons / {lic}"


def append_credit(credits: Path, out: Path, meta: dict):
    row = (f"| `{out.name}` | {meta['title'][5:]} | {meta['artist'] or '?'} | {meta['page']} | {meta['licence'] or '?'}"
           f"{' (' + meta['licence_url'] + ')' if meta['licence_url'] else ''}; attribution required: "
           f"{meta['attribution_required'] or '?'}; fetched {date.today()} via commons_fetch.py ({meta['size']}) | "
           f"{credit_line(meta)} |")
    if not credits.exists():
        credits.write_text("# Photo credits\n\n| File | Title | Author | Source page | Licence | On-screen credit |\n"
                           "|---|---|---|---|---|---|\n")
    txt = credits.read_text()
    if row.split(" | ")[0] in txt and meta["page"] in txt:
        print(f"[commons] {credits} already lists {out.name}")
        return
    credits.write_text(txt.rstrip("\n") + "\n" + row + "\n")
    print(f"[commons] credit row added to {credits}")


def queue_edit(fn):
    q = json.loads(QUEUE.read_text()) if QUEUE.exists() else []
    q = fn(q)
    if q:
        QUEUE.write_text(json.dumps(q, indent=1) + "\n")
    elif QUEUE.exists():
        QUEUE.unlink()
    return q


def fetch(title, out: Path, width, credits: Path | None, tries, base_wait) -> int:
    try:
        meta = info(title, width, tries, base_wait)
        data = _get(meta["url"], tries, base_wait)
    except (urllib.error.HTTPError, urllib.error.URLError) as e:
        # 429/503 after all retries, or the host is refused (e.g. the network allow-list) -> fetch later
        reason = f"HTTP {e.code}" if isinstance(e, urllib.error.HTTPError) else f"network: {e.reason}"
        if isinstance(e, urllib.error.HTTPError) and e.code not in (429, 503):
            raise
        queue_edit(lambda q: [x for x in q if x["out"] != str(out)] +
                   [{"title": title, "out": str(out.resolve()), "width": width, "credits": str(credits) if credits else None,
                     "queued": str(date.today()), "reason": reason[:200]}])
        print(f"[commons] {reason}; queued in {QUEUE} - run `commons_fetch.py --queue` later", file=sys.stderr)
        return 3
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_name(out.name + ".part")
    tmp.write_bytes(data)
    from PIL import Image
    with Image.open(tmp) as im:
        im.verify()
    tmp.replace(out)
    print(f"[commons] saved {out} ({len(data) / 1e6:.1f} MB, {meta['size']}); licence {meta['licence'] or '?'}")
    append_credit(credits or out.parent / "CREDITS.md", out, meta)
    queue_edit(lambda q: [x for x in q if x["out"] != str(out)])
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("title", nargs="?", help='Commons file title, e.g. "File:Earth.jpg"')
    ap.add_argument("out", nargs="?", help="where to save it")
    ap.add_argument("--width", type=int, default=2400)
    ap.add_argument("--credits", help="CREDITS.md to append to (default: next to OUT)")
    ap.add_argument("--tries", type=int, default=6)
    ap.add_argument("--wait", type=float, default=10.0, help="first backoff wait in seconds (doubles each retry)")
    ap.add_argument("--queue", action="store_true", help="retry every entry in the fetch-later queue")
    a = ap.parse_args()
    if a.queue:
        q = json.loads(QUEUE.read_text()) if QUEUE.exists() else []
        if not q:
            print("[commons] queue empty")
        rc = 0
        for x in q:
            rc = max(rc, fetch(x["title"], Path(x["out"]), x["width"], Path(x["credits"]) if x.get("credits") else None,
                               a.tries, a.wait))
        sys.exit(rc)
    if not (a.title and a.out):
        ap.error("title and out are required (or --queue)")
    sys.exit(fetch(a.title, Path(a.out), a.width, Path(a.credits) if a.credits else None, a.tries, a.wait))


if __name__ == "__main__":
    main()
