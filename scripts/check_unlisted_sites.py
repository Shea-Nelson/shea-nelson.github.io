#!/usr/bin/env python3
"""Report public GitHub Pages sites that the All pages index (index.html) does not link to.

    python3 scripts/check_unlisted_sites.py            # report only, always exit 0
    python3 scripts/check_unlisted_sites.py --strict   # exit 1 when something is unlisted
    python3 scripts/check_unlisted_sites.py --owner Shea-Nelson --index index.html

It lists the owner's public repositories that have GitHub Pages turned on, then checks
whether index.html links to https://<owner>.github.io/<repo>/ for each one. It never edits
the index: adding a site to the page is Shea's call.

Sites left off on purpose go in scripts/index-ignore.json as {"<repo>": "why"} and stop
being reported. The index repo itself is never reported.

Set GITHUB_TOKEN to raise the GitHub API rate limit (60 requests an hour without one).
"""
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IGNORE_FILE = Path(__file__).resolve().parent / "index-ignore.json"


def arg(argv, name, default):
    return argv[argv.index(name) + 1] if name in argv else default


def fetch_repos(owner):
    repos, page = [], 1
    while True:
        request = urllib.request.Request(
            "https://api.github.com/users/%s/repos?per_page=100&type=owner&page=%d" % (owner, page),
            headers={"Accept": "application/vnd.github+json", "User-Agent": "all-pages-index-check"},
        )
        token = os.environ.get("GITHUB_TOKEN")
        if token:
            request.add_header("Authorization", "Bearer " + token)
        with urllib.request.urlopen(request, timeout=30) as response:
            batch = json.load(response)
        repos.extend(batch)
        if len(batch) < 100:
            return repos
        page += 1


def published_sites(repos, owner):
    """Public, non-archived repos with Pages on, other than the index repo itself."""
    index_repo = (owner + ".github.io").lower()
    return sorted(
        (r for r in repos if r.get("has_pages") and not r.get("private") and not r.get("archived")
         and r["name"].lower() != index_repo),
        key=lambda r: r["name"].lower(),
    )


def listed_names(index_html, owner):
    """Repo names the index links to, as https://<owner>.github.io/<repo>/..."""
    pattern = r"https?://%s\.github\.io/([A-Za-z0-9._-]+)" % re.escape(owner.lower())
    return {m.lower() for m in re.findall(pattern, index_html, flags=re.I)}


def main(argv):
    owner = arg(argv, "--owner", "Shea-Nelson")
    index_path = ROOT / arg(argv, "--index", "index.html")
    ignore = json.loads(IGNORE_FILE.read_text()) if IGNORE_FILE.exists() else {}
    ignore = {k.lower(): v for k, v in ignore.items()}

    sites = published_sites(fetch_repos(owner), owner)
    listed = listed_names(index_path.read_text(), owner)
    names = {s["name"].lower() for s in sites}

    unlisted = [s for s in sites if s["name"].lower() not in listed and s["name"].lower() not in ignore]
    ignored = [s for s in sites if s["name"].lower() not in listed and s["name"].lower() in ignore]
    missing = sorted(n for n in listed if n not in names and n != owner.lower() + ".github.io")

    print("%d published public sites, %d linked from %s" % (
        len(sites), len([s for s in sites if s["name"].lower() in listed]), index_path.name))
    if unlisted:
        print("\nNot on the index (%d):" % len(unlisted))
        for s in unlisted:
            print("  %-28s https://%s.github.io/%s/  %s" % (s["name"], owner.lower(), s["name"], (s.get("description") or "").strip()))
    else:
        print("\nEvery published site is on the index.")
    if ignored:
        print("\nLeft off on purpose (scripts/index-ignore.json): " + ", ".join(
            "%s (%s)" % (s["name"], ignore[s["name"].lower()]) for s in ignored))
    if missing:
        print("\nLinked from the index but not a public Pages repo (check for a rename or removal): " + ", ".join(missing))
    print("\nThis check only reports. Nothing was added to the index.")
    return 1 if unlisted and "--strict" in argv else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
