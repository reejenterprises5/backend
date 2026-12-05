#!/usr/bin/env python3
"""Download real pictures from Wikimedia Commons for the "image" scene element, with licence checks and credits.

    python3 pipeline/fetch_images.py EP images.json            # -> episodes/EP/work/images/ + credits.json
    python3 pipeline/fetch_images.py EP images.json --dry-run  # only look up licences, download nothing

images.json is a list of Commons file titles (strings, with or without the "File:" prefix) or objects
{"title": "File:Foo.jpg", "name": "chip"} (name = local file name without extension; default = from the title).

Only public domain, CC0, CC BY and CC BY-SA files are accepted; everything else (NC, ND, GFDL-only, fair use,
unknown) is REFUSED and reported. Downloads an ~800 px wide version (--width). One refused/missing file never
stops the run: it is reported at the end (exit code 1 if anything failed). A local folder channel/images/ (files +
credits.json, same format as work/images/credits.json) is tried BEFORE the network, and every download is copied
there for the next episode. If the network is blocked (HTTP 403 from the proxy, or 3 HTTP 429 in a row, ~15 s) the
run STOPS at once and lists the rest as "USE FALLBACK" (draw them in code); never wait half an hour. Polite to the API: descriptive User-Agent, >= 2 s between
requests, exponential backoff on HTTP 429/5xx. Prints a credits block ready for the video description.
Network trouble (Commons unreachable) is reported clearly; nothing is invented offline.
"""
from __future__ import annotations

import argparse
import html
import json
import re
import shutil
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import CHANNEL, episode_dir  # noqa: E402

API = "https://commons.wikimedia.org/w/api.php"
UA = "ChannelPipeline/1.0 (educational explainer videos)"
MIN_GAP = 2.0          # seconds between any two requests
_last = [0.0]
MAX_429 = 3            # consecutive HTTP 429 answers before giving up on the network
_429 = [0]
CACHE_DIR = CHANNEL / "images"

OK_LICENSE = re.compile(r"^(public domain|pd([- ].*)?|cc0.*|cc[- ]zero.*|cc[- ]by([- ]sa)?[- ]\d(\.\d)?.*)$", re.I)
BAD_WORDS = re.compile(r"(^|[- ])(nc|nd)([- ]|$)|gfdl|fair use|non-?commercial|no ?deriv", re.I)


class Refused(Exception):
    pass


class Blocked(Exception):
    """The network refuses us (proxy 403 / repeated 429): stop and use the fallback (draw it in code)."""


def say(msg: str):
    print(msg, flush=True)


def http_get(url: str, tries: int = 5, binary: bool = False):
    """GET with the polite gap, a descriptive User-Agent and backoff on 429/5xx. Raises on final failure."""
    delay = 5.0
    for attempt in range(1, tries + 1):
        wait = MIN_GAP - (time.time() - _last[0])
        if wait > 0:
            time.sleep(wait)
        _last[0] = time.time()
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
            _last[0] = time.time()
            _429[0] = 0
            return data if binary else data.decode("utf-8")
        except urllib.error.HTTPError as e:
            if e.code == 403:
                raise Blocked(f"HTTP 403 for {urllib.parse.urlparse(url).netloc} (agent proxy / host not allowed)") from e
            if e.code == 429:
                _429[0] += 1
                if _429[0] >= MAX_429:
                    raise Blocked(f"HTTP 429 {_429[0]} times in a row (rate limited)") from e
            if e.code in (429, 500, 502, 503, 504) and attempt < tries:
                ra = e.headers.get("Retry-After")
                pause = float(ra) if ra and ra.replace(".", "").isdigit() else delay
                print(f"  HTTP {e.code}; waiting {pause:.0f}s before retry {attempt}/{tries - 1}", file=sys.stderr)
                time.sleep(pause)
                delay *= 2
                continue
            raise
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            if attempt < tries:
                print(f"  network error ({e}); retry {attempt}/{tries - 1} in {delay:.0f}s", file=sys.stderr)
                time.sleep(delay)
                delay *= 2
                continue
            raise
    raise RuntimeError("unreachable")


def strip_html(s: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s or ""))).strip()


def norm_title(t: str) -> str:
    t = t.strip().replace("_", " ")
    return t if re.match(r"^(file|image):", t, re.I) else "File:" + t


def check_license(meta: dict) -> tuple[str, str]:
    """Return (license short name, licence URL) or raise Refused."""
    g = lambda k: strip_html((meta.get(k) or {}).get("value", ""))
    short = g("LicenseShortName") or g("License")
    url = g("LicenseUrl")
    if not short:
        raise Refused("no licence information on the file page")
    if g("Restrictions") and "personality" not in g("Restrictions").lower():
        raise Refused(f"restrictions: {g('Restrictions')}")
    if BAD_WORDS.search(short) or not OK_LICENSE.match(short):
        raise Refused(f"licence {short!r} is not public domain / CC0 / CC BY / CC BY-SA")
    return short, url


def query(titles: list[str], width: int) -> dict:
    qs = urllib.parse.urlencode({
        "action": "query", "format": "json", "formatversion": "2", "titles": "|".join(titles),
        "prop": "imageinfo", "iiprop": "url|extmetadata|size|mime", "iiurlwidth": str(width), "redirects": "1"})
    data = json.loads(http_get(f"{API}?{qs}"))
    out = {}
    redir = {r["from"]: r["to"] for r in data.get("query", {}).get("redirects", [])}
    norm = {n["from"]: n["to"] for n in data.get("query", {}).get("normalized", [])}
    pages = {p["title"]: p for p in data.get("query", {}).get("pages", [])}
    for t in titles:
        key = redir.get(norm.get(t, t), norm.get(t, t))
        out[t] = pages.get(key)
    return out


def local_name(title: str, name: str | None, url: str) -> str:
    ext = Path(urllib.parse.urlparse(url).path).suffix.lower() or ".jpg"
    base = name or re.sub(r"^file:", "", title, flags=re.I).rsplit(".", 1)[0]
    base = re.sub(r"[^A-Za-z0-9]+", "-", base).strip("-").lower()[:60] or "image"
    return base + ext


def credit_line(c: dict) -> str:
    return f"\"{re.sub(r'^File:', '', c['title'])}\" by {c['author']}, {c['license']}" + \
           (f" ({c['license_url']})" if c.get("license_url") else "") + f" - {c['source_page']}"


def find_cached(title: str, name: str | None):
    """(file path, credit dict) from channel/images/ for this Commons title, or None. Needs credits.json so the credit
    line is never lost; a file without a credit entry is not used."""
    cj = CACHE_DIR / "credits.json"
    if not cj.is_file():
        return None
    try:
        creds = json.loads(cj.read_text())
    except ValueError:
        return None
    for fname, c in creds.items():
        f = CACHE_DIR / fname
        if f.is_file() and norm_title(c.get("title", "")) == title and (not name or f.stem == re.sub(r"[^A-Za-z0-9]+", "-", name).strip("-").lower()[:60]):
            return f, c
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("episode")
    ap.add_argument("list", help="JSON file: list of Commons file titles")
    ap.add_argument("--width", type=int, default=800, help="thumbnail width (default 800; smaller = faster, fewer 429s)")
    ap.add_argument("--dry-run", action="store_true", help="look up licences only")
    ap.add_argument("--no-cache", action="store_true", help="ignore channel/images/")
    a = ap.parse_args()

    ep = episode_dir(a.episode)
    items = json.loads(Path(a.list).read_text())
    if not isinstance(items, list) or not items:
        sys.exit("list must be a non-empty JSON array of titles or {title, name} objects")
    want = [(norm_title(i if isinstance(i, str) else i["title"]), None if isinstance(i, str) else i.get("name")) for i in items]
    out_dir = ep / "work" / "images"
    out_dir.mkdir(parents=True, exist_ok=True)
    cred_path = out_dir / "credits.json"
    credits = json.loads(cred_path.read_text()) if cred_path.exists() else {}
    failed: list[tuple[str, str]] = []
    got = []
    blocked = None

    # 1. local cache first (no network)
    todo = []
    for title, name in want:
        hit = None if a.no_cache else find_cached(title, name)
        if not hit:
            todo.append((title, name))
            continue
        f, c = hit
        if not a.dry_run:
            shutil.copy2(f, out_dir / f.name)
            credits[f.name] = dict(c, local_file=f"work/images/{f.name}")
            cred_path.write_text(json.dumps(credits, indent=2, ensure_ascii=False))
        got.append(credits.get(f.name, c))
        say(f"OK   {title} -> {f.name} [{c.get('license', '?')}] (from channel/images cache, no network)")

    # 2. licence lookup: one API request per 20 titles
    infos = {}
    for i in range(0, len(todo), 20):
        batch = [t for t, _ in todo[i:i + 20]]
        say(f"looking up {len(batch)} file(s) on Commons ...")
        try:
            infos.update(query(batch, a.width))
        except Blocked as e:
            blocked = str(e)
            break
        except Exception as e:  # noqa: BLE001
            for t in batch:
                failed.append((t, f"Commons API not reachable / failed: {e!r}"))
    if blocked:
        for t, _ in todo:
            failed.append((t, f"USE FALLBACK (network blocked: {blocked})"))
        todo = []

    # 3. download one by one, with progress
    for n, (title, name) in enumerate(todo, 1):
        if blocked:
            failed.append((title, f"USE FALLBACK (network blocked: {blocked})"))
            continue
        if any(title == f[0] for f in failed):
            continue
        try:
            say(f"[{n}/{len(todo)}] {title}")
            page = infos.get(title)
            if not page or page.get("missing") or not page.get("imageinfo"):
                raise Refused("file not found on Commons (check the exact title)")
            ii = page["imageinfo"][0]
            meta = ii.get("extmetadata", {})
            lic, lic_url = check_license(meta)
            if not str(ii.get("mime", "")).startswith("image/"):
                raise Refused(f"not an image ({ii.get('mime')})")
            url = ii.get("thumburl") or ii["url"]
            if ii.get("width", 0) and ii["width"] <= a.width:
                url = ii["url"]                            # original is already small enough
            author = strip_html((meta.get("Artist") or {}).get("value", "")) or "unknown author"
            fname = local_name(page["title"], name, url)
            c = {"title": page["title"], "author": author, "license": lic, "license_url": lic_url,
                 "source_page": ii.get("descriptionurl", ""), "source_file": url, "local_file": f"work/images/{fname}",
                 "width": ii.get("thumbwidth") or ii.get("width"), "height": ii.get("thumbheight") or ii.get("height")}
            if not a.dry_run:
                data = http_get(url, binary=True)
                (out_dir / fname).write_bytes(data)
                credits[fname] = c
                cred_path.write_text(json.dumps(credits, indent=2, ensure_ascii=False))
                CACHE_DIR.mkdir(exist_ok=True)             # keep a copy for the next episode
                (CACHE_DIR / fname).write_bytes(data)
                cc = json.loads((CACHE_DIR / "credits.json").read_text()) if (CACHE_DIR / "credits.json").exists() else {}
                cc[fname] = c
                (CACHE_DIR / "credits.json").write_text(json.dumps(cc, indent=2, ensure_ascii=False))
            got.append(c)
            say(f"OK   {page['title']} -> {fname} [{lic}]")
        except Refused as e:
            failed.append((title, f"REFUSED: {e}"))
        except Blocked as e:
            blocked = str(e)
            failed.append((title, f"USE FALLBACK (network blocked: {blocked})"))
        except Exception as e:  # noqa: BLE001
            failed.append((title, f"download failed: {e!r}"))

    for t, why in failed:
        say(f"FAIL {t}: {why}")
    if got:
        say("\n--- credits for the video description ---\nPictures:")
        for c in got:
            say("- " + credit_line(c))
        say("-----------------------------------------")
        say(f"short on-screen credit example: \"Photo: {got[0]['author']}, {got[0]['license']}\"")
    if blocked:
        say("NETWORK BLOCKED - stopped early. Draw the failed pictures in code (plan: drawn-in-code) or ask the owner for the "
            "files; do not wait for a retry. Hosts needed: commons.wikimedia.org, upload.wikimedia.org.")
    elif not got and failed and all("not reachable" in w for _, w in failed):
        say("Commons looks unreachable from this environment (network/proxy); pictures must be supplied another way.")
    say(f"{len(got)} ok, {len(failed)} failed" + ("" if not a.dry_run else " (dry run: nothing downloaded)"))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
