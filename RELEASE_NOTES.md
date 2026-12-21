# Moby Thesaurus II for Apple Dictionary — v1.1.0

A refined, hyperlinked **native macOS Dictionary source** built from Grady Ward's public-domain **Moby Thesaurus II** (30,260 source records).

## What's new in v1.1.0

- **Clickable cross-references (65.2% linked):** over **1.64 million** related terms that are themselves Moby headwords now link directly (`x-dictionary:r:`) so clicking any linked word inside Dictionary.app jumps straight to its entry.
- **Exact-case duplicate merge:** `cackle` (previously two competing entries — bird sounds vs. laughter) is now merged cleanly into one entry with labeled groups (`Group 1 · 40 terms`, `Group 2 · 198 terms`).
- **Homograph cross-links:** all **64** case-distinct homograph pairs (e.g., `lady` / `Lady`, `earth` / `Earth`, `red` / `Red`, `west` / `West`, `man` / `Man`) include a clickable **`Also see:`** link to their counterpart.
- **Cleaner term lists:** removed **374** entries' internal duplicate terms and **159** entries' self-references, and fixed **9,037** entries whose ASCII sort placed capitalized proper nouns before lowercase words (`apple` before `Word`).
- **Alphabetical letter grouping for long entries:** entries with more than 60 terms (up to 1,447!) are split into compact A–Z sections with letter pills for effortless scanning.
- **Light + Dark Mode typography:** full `@media (prefers-color-scheme: dark)` styling, muted link colors with hover underlines, comfortable line height, and crisp native macOS typography.
- **Cleaner install script:** `scripts/install-macos.sh` moves any replaced `.dictionary` bundle to `~/.Trash/` instead of leaving `.backup.*` copies inside `~/Library/Dictionaries/`.

## Contents

- **`Moby Thesaurus II.dictionary.zip`**: compiled Apple Dictionary bundle ready for `~/Library/Dictionaries`.
- **`SHA256SUMS.txt`**: SHA-256 checksum for verifying the ZIP.

## Install

1. Download **`Moby Thesaurus II.dictionary.zip`** and **`SHA256SUMS.txt`**.
2. Optionally verify: `shasum -a 256 -c SHA256SUMS.txt`.
3. Unzip `Moby Thesaurus II.dictionary.zip`.
4. Open Finder → **Go → Go to Folder** → **`~/Library/Dictionaries`**, and move **`Moby Thesaurus II.dictionary`** inside.
5. Quit and reopen **Dictionary**, open **Dictionary → Settings**, tick **Moby Thesaurus II**, and optionally drag it upward.
6. Test *melancholy*, *cackle*, *lady*, *Lady*, or *disquiet*, and click any related term to jump straight to it.

## Attribution & limits

**Moby Thesaurus II data:** Grady Ward, public-domain grant (January 2001), Project Gutenberg #3202. **Code & documentation:** MIT. Moby lists broad semantic associates — not every term is an interchangeable synonym, and not every term is itself a Moby headword.
