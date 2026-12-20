# 5e-srd-themes

Text overlays that retheme the D&D 5e SRD 5.2 (2024) per setting. The `dungeon_explorer` app fetches them.

- Follow [GUIDE.md](GUIDE.md) for any writing task.
- Never edit `source/`. It is a pinned copy of the English SRD, and `manifest.json` holds its hashes.
- Never change or drop anything listed in [locked-terms.json](locked-terms.json).
- Write the glossary first, then stop for the user's review. Write no descriptions before they approve it.
- Run `python tools/check.py <key>` after every file and fix all problems.
- Work on one setting at a time, inside `2024/<key>/`.
