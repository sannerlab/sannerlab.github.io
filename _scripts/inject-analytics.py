#!/usr/bin/env python3
"""Add the GoatCounter snippet to the pre-built docs that Quarto copies without rendering.

Quarto puts _includes/analytics.html on every page it renders (include-after-body in
_quarto.yml), but adapt/ and wewos/ are finished HTML synced from other repos and copied as
resources. This post-render script inserts the same snippet before </body> in their copies in the
output directory. Pages that already have it are left alone, so running it twice is harmless.
"""
import os
import pathlib
import re
import sys

project = pathlib.Path(__file__).resolve().parent.parent
output = pathlib.Path(os.environ.get("QUARTO_PROJECT_OUTPUT_DIR", project / "_site"))
if not output.is_absolute():
    output = project / output
snippet = (project / "_includes" / "analytics.html").read_text(encoding="utf-8")

added = 0
for folder in ("adapt", "wewos"):
    for page in sorted((output / folder).rglob("*.html")):
        html = page.read_text(encoding="utf-8")
        if "data-goatcounter" in html:
            continue
        # insert before the last </body>, or at the end if there is none
        ends = list(re.finditer(r"</body\s*>", html, re.IGNORECASE))
        at = ends[-1].start() if ends else len(html)
        page.write_text(html[:at] + snippet + html[at:], encoding="utf-8")
        added += 1

print(f"inject-analytics: added the GoatCounter snippet to {added} page(s) in adapt/ and wewos/",
      file=sys.stderr)
