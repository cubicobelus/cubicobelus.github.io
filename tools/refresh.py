"""Refresh the game cards in index.html.

games.json is the hand-kept list (id, title, play path; optional "repo"
when the repo name differs from the id, "btn" for a button that shouldn't say
Play, "ico" for an icon path when the live page has no icon link, "img" for a
picture kept in this repo). For each
game this reads:
  - description, screenshot and tab icon: from its live page (og:description,
    og:image and its icon link)
  - updated date: the latest commit on the repo's default branch
  - version: the repo's latest release tag, if it has one
then rewrites the card data in index.html, in games.json order. If a lookup fails, the
card keeps its previous value, so one flaky request never blanks a card.

Run: python tools/refresh.py   (set GH_TOKEN or GITHUB_TOKEN to avoid API rate limits)
"""
import html
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://cubicobelus.github.io/"
API = "https://api.github.com/repos/cubicobelus/"
START, END = "/*CARDS*/", "/*END CARDS*/"
TOKEN = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")


def get(url, api=False):
    headers = {"User-Agent": "games-showcase-refresh"}
    if api:
        headers["Accept"] = "application/vnd.github+json"
        if TOKEN:
            headers["Authorization"] = "Bearer " + TOKEN
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read().decode("utf-8", "replace")


def meta(page, prop):
    for tag in re.findall(r"<meta\b[^>]*>", page, re.I):
        if re.search(r'(property|name)\s*=\s*["\']%s["\']' % re.escape(prop), tag, re.I):
            m = re.search(r'content\s*=\s*"([^"]*)"', tag, re.I) or re.search(r"content\s*=\s*'([^']*)'", tag, re.I)
            if m:
                return html.unescape(m.group(1)).strip()
    return None


def icon(page, base):
    """The page's tab icon as a full URL (data: URIs are kept as they are)."""
    for tag in re.findall(r"<link\b[^>]*>", page, re.I):
        if re.search(r'rel\s*=\s*["\'](shortcut )?icon["\']', tag, re.I):
            m = re.search(r'href\s*=\s*"([^"]*)"', tag, re.I) or re.search(r"href\s*=\s*'([^']*)'", tag, re.I)
            if m:
                return urllib.parse.urljoin(base, html.unescape(m.group(1)).strip())
    return None


def lookup(game, old):
    card = {k: game[k] for k in ("id", "t", "play")}
    if game.get("repo"):
        card["repo"] = game["repo"]
    if game.get("btn"):
        card["btn"] = game["btn"]
    repo = game.get("repo") or game["id"]
    failed = {}  # field -> error; those fields keep their old value
    errors = (urllib.error.URLError, OSError, ValueError, KeyError, IndexError)

    try:
        page = get(SITE + game["play"])
        card["d"] = meta(page, "og:description") or meta(page, "description")
        card["img"] = game.get("img") or meta(page, "og:image")
        card["ico"] = SITE + game["ico"] if game.get("ico") else icon(page, SITE + game["play"])
    except errors as e:
        failed["d"] = failed["img"] = failed["ico"] = e
    try:
        commit = json.loads(get(API + repo + "/commits?per_page=1", api=True))[0]
        card["u"] = commit["commit"]["committer"]["date"]
    except errors as e:
        failed["u"] = e
    try:
        card["v"] = json.loads(get(API + repo + "/releases/latest", api=True))["tag_name"]
    except urllib.error.HTTPError as e:
        if e.code != 404:  # 404 means no releases: the card shows no version
            failed["v"] = e
    except errors as e:
        failed["v"] = e

    for k in ("d", "img", "ico", "u"):
        if not card.get(k):
            failed.setdefault(k, "empty")
    for k, e in failed.items():
        print("  %s: %s lookup failed (%s); keeping old value" % (game["id"], k, e), file=sys.stderr)
        if old.get(k):
            card[k] = old[k]
    return card


def main():
    games = json.loads((ROOT / "games.json").read_text(encoding="utf-8"))
    index = ROOT / "index.html"
    text = index.read_text(encoding="utf-8")
    a, b = text.index(START) + len(START), text.index(END)
    old = {c["id"]: c for c in json.loads(text[a:b].strip().removeprefix("const G=").rstrip(";"))}

    cards = [lookup(g, old.get(g["id"], {})) for g in games]
    missing = [c["id"] for c in cards if not (c.get("d") and c.get("img") and c.get("u"))]
    if missing:
        sys.exit("No data for: %s (check its live page and repo)" % ", ".join(missing))

    body = "const G=[\n" + ",\n".join(json.dumps(c, ensure_ascii=False) for c in cards) + "\n];"
    new = text[:a] + "\n" + body + "\n" + text[b:]
    if new != text:
        index.write_text(new, encoding="utf-8", newline="\n")
        print("index.html updated")
    else:
        print("no changes")


if __name__ == "__main__":
    main()
