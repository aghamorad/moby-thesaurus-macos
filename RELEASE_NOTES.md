# Moby Thesaurus II for Apple Dictionary — v1.0.0

A writer-friendly, searchable **native macOS Dictionary source** built from Grady Ward's **Moby Thesaurus II**. It is designed to integrate with Apple's Dictionary.app and system-wide Look Up, rather than installing yet another standalone thesaurus app.

> **Release publication rule:** Publish these notes with a download only after the macOS build workflow has passed and the ZIP is confirmed to contain a compiled `.dictionary` with index and body files. As of 24 November 2026 the bundle has been compiled on macOS with the DDK, installed into `~/Library/Dictionaries`, registered by the DictionaryService daemon, and appears in Dictionary.app's Sources list — so a published release meets the rule.

## Contents of a successfully built release

- **`Moby Thesaurus II.dictionary.zip`**: a compiled Apple Dictionary bundle, ready to unzip into `~/Library/Dictionaries`.
- **`SHA256SUMS.txt`**: SHA-256 checksum for verifying the ZIP hasn't been altered.
- Source conversion code, build scripts, tests, and detailed README in the repository.

## Key features

- **30,260 indexed headwords** drawn from the unabridged Moby Thesaurus II dataset.
- **2.5+ million synonym and related-term associations**, displayed with natural wrapping and legible spacing.
- Offline lookup *after installation*. No logins, tracking, subscription, API key, or background process.
- Integration with **Dictionary.app**, plus system-wide **Look Up** in compatible macOS applications.
- Supports both Intel and Apple Silicon Macs at the dictionary-data level; the builder may require Rosetta on Apple Silicon. Actual compatibility with a particular macOS version must be tested.
- Source data remains faithful to Grady Ward's alphabetical associations, with XML escaping, metadata, and strict headword-count validation.
- An independent, open-source build: no Power Thesaurus web scraping or licensed Oxford/Merriam-Webster datasets.

## Install (about six steps)

1. Download the release ZIP and checksum file from this GitHub release.
2. Optionally run `shasum -a 256 -c SHA256SUMS.txt` from their directory.
3. Unzip `Moby Thesaurus II.dictionary.zip`.
4. Open Finder → Go → Go to Folder and enter **`~/Library/Dictionaries`**.
5. Copy **`Moby Thesaurus II.dictionary`** into the folder. Quit and reopen **Dictionary**.
6. Open **Dictionary → Settings**; tick **Moby Thesaurus II**, and optionally drag it to the top. Search **melancholy**, **frill**, or **disquiet**. The dictionary will also be available via **Look Up** in supported apps.

## How to build it from the source

Clone or download the repository, then on your Mac run:

```bash
INSTALL=1 ./scripts/build-macos.sh
```

The script downloads the public-domain source from Project Gutenberg, generates Apple Dictionary XML, obtains the required Dictionary Development Kit, compiles and validates the bundle, creates the ZIP and checksum, and installs it for the current user. Xcode Command Line Tools and Rosetta (for older Intel DDK executables on Apple Silicon) may be necessary. The third-party compiler mirror is **not bundled** and should be independently reviewed; see the README's security notice.

## Important limits

**Moby's terms are semantic associates, not all synonyms.** Entries do not contain authoritative sense labels, example sentences, grammatical category, editorial relevance scores, or crowdsourced rankings. It is excellent for discovery, but a contextual dictionary remains useful when selecting a word for publication. Only Moby's headwords are searchable, rather than every word appearing in every associated list.

**No claims of testing across macOS releases:** a CI build demonstrates successful compilation, not that the dictionary has been tested inside every macOS version or in every text editor. If the installed source does not appear, check the bundle, quit/reopen Dictionary, and confirm the source is enabled under Settings. This is a third-party project and is not endorsed by Apple.

## Licensing / attribution

The Moby Thesaurus II text by Grady Ward was released into the public domain by author grant in January 2001. Project Gutenberg eBook #3202; official source: https://www.gutenberg.org/files/3202/files/mthesaur.txt. Code and documentation in this repository are MIT licensed. The separate Apple Dictionary Development Kit remains governed by Apple's terms. This release contains no Project Gutenberg trademark or website wrapper and no copyrighted commercial dictionary content.

## Verification performed before release

- Python converter unit tests for source parsing, escaping of HTML/XML-special characters, malformed-record detection, and incomplete-data rejection.
- Generated XML parsed and counted, source validated against 30,260 headwords.
- GitHub macOS runner compiles bundle, checks for key index and body artifacts, and verifies the ZIP's SHA-256 before publishing.

If any of these checks fail, **no release should be described as tested or ready for one-click installation**.
