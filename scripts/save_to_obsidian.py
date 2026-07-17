#!/usr/bin/env python3
"""
Map all BiliNote markdown files to their titles and save to Obsidian.

Usage:
    python save_to_obsidian.py

Edit the `videos` list below to customize the mapping from task IDs to Obsidian paths.
"""

import json
from pathlib import Path

NOTES_DIR = Path("D:/BiliNote/backend/note_results")
OBSIDIAN_VAULT = Path("E:/obsidian/Obsidian Vault")

# ============================================================
# EDIT THIS LIST — map task IDs to Obsidian target paths
# Format: ("file_id", title_override_or_None, "obsidian/subpath.md")
# ============================================================
videos = [
    # (file_id, title_override, obsidian_path)
]

for file_id, title_override, obs_path in videos:
    md_file = NOTES_DIR / f"{file_id}_markdown.md"
    if not md_file.exists():
        print(f"MISSING: {md_file.name}")
        continue

    content = md_file.read_text(encoding="utf-8")

    # Fix the source link line
    if content.startswith("> 来源链接："):
        newline = content.find("\n")
        source_line = content[:newline].strip()
        content = content[newline + 1:].strip()

    # Write to Obsidian
    target = OBSIDIAN_VAULT / obs_path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    print(f"OK: {obs_path} ({len(content)} chars)")

print("\nDone!")
