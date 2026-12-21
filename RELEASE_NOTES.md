# Morad's Thesaurus — v1.2.0

A personalized, hyperlinked **native macOS Dictionary source** built on Grady Ward's public-domain **Moby Thesaurus II** (30,260 source records).

## What's new in v1.2.0

- **Personalized display name:** renamed the bundle and Dictionary.app label from `Moby Thesaurus II` to **`Morad's Thesaurus`**, with Grady Ward's public-domain credit preserved inside the entry footer and bundle metadata (`DCSDictionaryCopyright` / `DCSDictionaryManufacturerName`).
- **Seamless upgrade:** `scripts/install-macos.sh` automatically moves any older `Moby Thesaurus II.dictionary` bundle in `~/Library/Dictionaries/` safely to `~/.Trash/`.
- Retains everything from `v1.1.0`: **1,643,360** clickable `x-dictionary:r:` cross-links (`65.2%`; `0` missing targets), merged `cackle` sense groups, `64` cross-linked homograph pairs (`lady` ↔ `Lady`), `496` duplicate terms & `150` self-references removed, case-insensitive sorting, A–Z letter pills for entries over 60 terms, and Light + Dark Mode CSS with `24px` horizontal padding.

## Contents

- **`Morad's Thesaurus.dictionary.zip`**: compiled Apple Dictionary bundle ready for `~/Library/Dictionaries`.
- **`SHA256SUMS.txt`**: SHA-256 checksum for verifying the ZIP.

## Install

1. Download **`Morad's Thesaurus.dictionary.zip`** and **`SHA256SUMS.txt`**.
2. Optionally verify: `shasum -a 256 -c SHA256SUMS.txt`.
3. Unzip `Morad's Thesaurus.dictionary.zip`.
4. Open Finder → **Go → Go to Folder** → **`~/Library/Dictionaries`**, move **`Morad's Thesaurus.dictionary`** inside (remove any older `Moby Thesaurus II.dictionary` copy if present).
5. Quit and reopen **Dictionary**, open **Dictionary → Settings**, tick **Morad's Thesaurus**, and optionally drag it upward.
6. Test *melancholy*, *cackle*, *lady*, *Lady*, or *disquiet*, and click any linked term to jump straight to it.

## Attribution & limits

**Underlying data:** Moby Thesaurus II by Grady Ward, public-domain grant (January 2001), Project Gutenberg #3202. **Code & documentation:** MIT. Moby lists broad semantic associates — not every term is an interchangeable synonym, and not every term is itself a headword.
