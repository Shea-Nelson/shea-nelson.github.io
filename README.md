# All pages

The index of everything Shea publishes on GitHub Pages, at https://shea-nelson.github.io/.

Moved here from `Shea-Nelson/workout-app/hub/` on Nov 10, 2026. Each app lives in its own repo; the shared header in `shelf/nav.js` links to them by absolute URL.

## Keeping the index complete

`python3 scripts/check_unlisted_sites.py` lists the public repos that have GitHub Pages on but are not linked from `index.html`, and any link on the page that no longer points at a published repo. It only reports; it never edits the index. Use `--strict` to make it exit 1 when something is unlisted.

Adding a site to the page stays a hand edit. If a site is left off on purpose, add it to `scripts/index-ignore.json` as `{"repo-name": "why"}` and the check stops reporting it.

