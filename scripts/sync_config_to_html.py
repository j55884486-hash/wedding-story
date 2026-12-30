#!/usr/bin/env python3
"""Sync config/wedding_data.json inline into index.html for zero-CORS standalone loading."""

from __future__ import annotations

import json
import re
from pathlib import Path

CONFIG_PATH = Path("config/wedding_data.json")
HTML_PATH = Path("index.html")


def main() -> None:
    if not CONFIG_PATH.exists() or not HTML_PATH.exists():
        raise SystemExit("Ensure both config/wedding_data.json and index.html exist.")

    cfg_text = json.dumps(json.loads(CONFIG_PATH.read_text(encoding="utf-8")), indent=2, ensure_ascii=False)
    html = HTML_PATH.read_text(encoding="utf-8")

    pattern = re.compile(
        r'(<script id="wedding-config" type="application/json">)(.*?)(</script>)',
        re.DOTALL,
    )
    if not pattern.search(html):
        raise SystemExit('Could not find <script id="wedding-config" type="application/json"> in index.html')

    updated = pattern.sub(lambda m: f"{m.group(1)}\n{cfg_text}\n  {m.group(3)}", html, count=1)
    HTML_PATH.write_text(updated, encoding="utf-8")
    print(f"Synced {CONFIG_PATH} inline into {HTML_PATH} ({len(cfg_text)} bytes).")


if __name__ == "__main__":
    main()
