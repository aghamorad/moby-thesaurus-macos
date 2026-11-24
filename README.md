# Moby Thesaurus II for macOS Dictionary

**The exceptionally broad, offline Moby thesaurus, designed as a native source for Apple's Dictionary.app and system-wide Look Up.**

> **Project status (2026-11-24):** A native `Moby Thesaurus II.dictionary` bundle has been compiled on macOS with Apple's Dictionary Development Kit and verified end-to-end: all 30,260 headwords convert to validated XML, the DDK produces a bundle with `Body.data`, `KeyText.data`, `KeyText.index`, `EntryID.data` and `EntryID.index`, the system DictionaryService daemon registers it as a source, and it appears in Dictionary.app's Settings → Sources list. A GitHub release with the compiled `.dictionary.zip` and checksums is published from the CI workflow when a version tag is pushed.

## Why Moby?

Moby Thesaurus II, compiled by Grady Ward, has **30,260 headwords** and **over 2.5 million synonym/related-term associations**. A useful resource for writers who want unexpected associations, not merely a handful of curated synonyms. **Warning:** not every association is an interchangeable synonym; the dataset has no sense disambiguation, part-of-speech labels, usage examples, frequency ranking or crowd-sourced voting.

## Install a compiled GitHub release (when one has actually been built)

1. In **Releases**, download **`Moby Thesaurus II.dictionary.zip`** and **`SHA256SUMS.txt`**.
2. Optionally verify SHA-256: `shasum -a 256 -c SHA256SUMS.txt` in the directory holding the ZIP.
3. Double-click the ZIP. It should extract **`Moby Thesaurus II.dictionary`**, a macOS *bundle* (Finder normally shows it as one icon).
4. Open **Dictionary.app → File → Open Dictionaries Folder**, or in Finder use **Go to Folder**: `~/Library/Dictionaries`.
5. Move the *entire* `.dictionary` bundle into that folder. Quit and reopen Dictionary.
6. **Dictionary → Settings**, tick **Moby Thesaurus II** and drag it upward to choose source order.
7. Test *melancholy*, *disquiet* or *frill*. Then select a word elsewhere and right-click **Look Up** or use the configured trackpad gesture.

If the source does not appear, make sure the file is an actual compiled bundle containing `Body.data` and `KeyText.index`, not an XML source folder. macOS may need a relaunch of Dictionary or a logout/login to reindex sources. Only change security settings if you understand the implications; the project does not require bypassing Gatekeeper.

## Build directly on your own Mac

**Requirements:** macOS, Python 3, Apple's command-line developer tools, `xmllint` and `xsltproc` (typically present on macOS), internet access during first build, and (on Apple Silicon when needed) Rosetta for the older Intel Dictionary Development Kit tools.

1. Download this repository ZIP, extract it in Finder.
2. Double-click **`BUILD-AND-INSTALL.command`** or open Terminal inside the folder and run:

   ```bash
   INSTALL=1 ./scripts/build-macos.sh
   ```

3. The build downloads original public-domain Moby text from Project Gutenberg, converts 30,260 headwords to DDK-compatible XML, fetches a mirror of Apple's DDK, compiles the bundle on your Mac, validates critical binary indexes, packages a ZIP, and copies the bundle into `~/Library/Dictionaries`.
4. Open Dictionary → Settings and enable **Moby Thesaurus II**.

**If macOS blocks `.command`:** run `bash ./BUILD-AND-INSTALL.command` manually. If Rosetta is required, install it through Apple's supported prompt or `softwareupdate --install-rosetta` after reviewing Apple's terms. If `python3` or tools are missing, run `xcode-select --install`. If the Apple DDK mirror is inaccessible, obtain the DDK from Apple's developer downloads and put it in `build/ddk` with `bin/build_dict.sh` accessible.

**Security note:** The convenience builder fetches executable compiler tools from the third-party mirror [`ikey4u/macddk`](https://github.com/ikey4u/macddk), which identifies itself as a copy of Apple's DDK extracted from Xcode 12.5 Additional Tools. It is not included in this repository and has not been audited here. Advanced users should replace it with Apple's official toolchain.

## Reproducibility and technical design

- Original flat-file Moby source (not redistributed): https://www.gutenberg.org/files/3202/files/mthesaur.txt
- Each nonempty record is split at commas; first field is the searchable **headword**, remaining fields are its alphabetically ordered related terms.
- One `d:entry` and `d:index` per Moby headword. Associated terms are displayed but are **not separately indexed**; indexing all 2.5m associations as headwords would produce misleading matches and make the bundle vastly larger.
- XML properly escapes ampersands, quotes, angle brackets; generated IDs are stable row numbers; XML is validated by Python and `xmllint`.
- Strictly requires the documented **30,260** headwords; a partial download fails rather than silently creating an incomplete dictionary.
- `source-statistics.json` is generated during build and reports actual headword/association counts, maximum entry size, and duplicates.
- Uses DDK `-v 10.11` output layout, where '10.11' is the DDK dictionary compatibility version, *not* a promise to run on all modern macOS releases.
- CI workflow `.github/workflows/build.yml` runs on a **macOS GitHub runner**, checks output bundle and SHA-256, publishes a GitHub release **only after successfully building** on a version tag such as `v1.0.0`.
- The source is not a background service, extension, executable app, or Power Thesaurus scraper; searches work in Apple's built-in Dictionary.app after installation.

## Troubleshooting

| Symptom | Check |
|---|---|
| 'Bad CPU type in executable' | Older DDK binaries may need Rosetta on Apple Silicon. |
| Dictionary source absent | Verify `.dictionary` bundle is inside `~/Library/Dictionaries`, then restart Dictionary and enable it in Settings. |
| Headword returns nothing | Moby only indexes its 30,260 headwords. Not all associated terms are themselves headwords. |
| Compiler fails, no ZIP | Look for the first DDK command error. XML conversion passing does not prove the macOS compiler will work. |
| “No module named …” | Only Python's standard library is required; check that you invoked `python3`. |
| Network download fails | Ensure the Project Gutenberg data URL and GitHub are reachable, or place original `mthesaur.txt` in `build/` and DDK in `build/ddk/`. |
| Built but Look Up doesn't show it | Check Dictionary's source order, then restart the app. Some macOS contexts offer a subset of dictionary sources. |

## Attribution and licenses

**Moby Thesaurus II data:** Grady Ward, public-domain grant dated January 2001. Project Gutenberg #3202 (https://www.gutenberg.org/ebooks/3202). This project does not include Project Gutenberg's rewrapped eBook and fetches the original `mthesaur.txt`. Copyright status varies by jurisdiction.

**Code and project documentation:** MIT (see `LICENSE`). **Compiler:** Apple's Dictionary Development Kit, separately licensed; downloaded at build time, not vendored. Apple and macOS are trademarks of Apple Inc. This project is unaffiliated with Apple, Grady Ward and Power Thesaurus.
