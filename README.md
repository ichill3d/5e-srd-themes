# 5e-srd-themes

The D&D 5e rules (SRD 5.2, 2024) reworded for other settings. Only names and descriptions change. Dice, numbers and rules terms stay the same.

| Setting | Folder | Status |
|---|---|---|
| Sci-Fi | `2024/scifi` | Brief only |
| Post-Apocalyptic | `2024/post_apocalyptic` | Classes, features, species, equipment, spells and small files written. Magic items, poisons and monsters to do |
| Horror | `2024/horror` | Brief only |
| Cyberpunk | `2024/cyberpunk` | Brief only |
| Steampunk | `2024/steampunk` | Brief only |

## Layout

```
GUIDE.md             how to write a setting
locked-terms.json    what must survive a rewrite
tools/check.py       checks a setting against the source (Python 3.9+)
source/2024/en/      the English SRD, pinned in manifest.json (never edited)
2024/<key>/
  theme.json         the brief: tone, what magic is, what to avoid
  glossary.json      every new name, reviewed before any prose
  en/5e-SRD-*.json   the overlay files, named like the source files
```

## Attribution

This work includes material from the System Reference Document 5.2 ("SRD 5.2") by Wizards of the Coast LLC, available at https://www.dndbeyond.com/srd. The SRD 5.2 is licensed under the Creative Commons Attribution 4.0 International License, available at https://creativecommons.org/licenses/by/4.0/legalcode.

**Changes were made:** the files in `2024/` rename and reword SRD material for other settings. Wizards of the Coast does not endorse them.

The JSON files in `source/` come from [5e-bits/5e-srd-api](https://github.com/5e-bits/5e-srd-api), under the MIT License in [source/LICENSE.md](source/LICENSE.md).
