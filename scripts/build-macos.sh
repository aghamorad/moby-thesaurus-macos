#!/bin/bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
NAME="Morad's Thesaurus"
BUILD="$ROOT/build"
SOURCE="$BUILD/mthesaur.txt"
XML_DIR="$BUILD/source"
DDK="$BUILD/ddk"
OBJ="$BUILD/objects"
DIST="$ROOT/dist"

if [[ "$(uname -s)" != Darwin ]]; then
  echo 'ERROR: Apple Dictionary bundles must be compiled on macOS.' >&2
  exit 2
fi
for c in python3 curl git xmllint xsltproc plutil ditto zip shasum; do
  command -v "$c" >/dev/null || { echo "Missing $c. Try xcode-select --install (or use macOS developer tools)." >&2; exit 2; }
done
mkdir -p "$BUILD" "$DIST"
if [[ ! -s "$SOURCE" ]]; then
  echo 'Downloading Moby Thesaurus II data...'
  # Gutenberg rate-limits and intermittently returns 503; fall back to the
  # Internet Archive copy of the same public-domain eBook #3202.
  curl --fail --location --retry 3 --show-error --silent \
    'https://www.gutenberg.org/files/3202/files/mthesaur.txt' --output "$SOURCE.tmp" \
  || curl --fail --location --retry 3 --show-error --silent \
    'https://archive.org/download/mobythesauruslis03202gut/mthesaur.txt' --output "$SOURCE.tmp"
  test -s "$SOURCE.tmp"
  mv "$SOURCE.tmp" "$SOURCE"
fi
python3 "$ROOT/scripts/convert.py" "$SOURCE" --output "$XML_DIR" --version "${VERSION:-1.2.0}"
xmllint --noout "$XML_DIR/Moby.xml"
plutil -lint "$XML_DIR/Moby.plist"
if [[ ! -x "$DDK/bin/build_dict.sh" ]]; then
  echo 'Fetching Apple Dictionary Development Kit mirror...'
  # macddk contains Apple's DDK binaries. Review its provenance and licensing.
  git clone --depth 1 'https://github.com/ikey4u/macddk.git' "$DDK"
fi
export DICT_DEV_KIT_OBJ_DIR="$OBJ"
# '10.11' denotes the DDK's index/layout compatibility option, not the target OS.
echo 'Compiling native macOS dictionary (Apple DDK)...'
sh "$DDK/bin/build_dict.sh" -v 10.11 "$NAME" \
  "$XML_DIR/Moby.xml" "$XML_DIR/Moby.css" "$XML_DIR/Moby.plist"
BUNDLE="$OBJ/$NAME.dictionary"
test -d "$BUNDLE" || { echo "ERROR: DDK did not create $BUNDLE" >&2; exit 1; }
for artifact in Body.data KeyText.index EntryID.index; do
  find "$BUNDLE" -name "$artifact" -type f -print -quit | grep -q . || {
    echo "ERROR: Compiled bundle is missing $artifact" >&2; exit 1;
  }
done
rm -rf "$DIST/$NAME.dictionary"
ditto "$BUNDLE" "$DIST/$NAME.dictionary"
(
  cd "$DIST"
  rm -f "$NAME.dictionary.zip"
  ditto -c -k --sequesterRsrc --keepParent "$NAME.dictionary" "$NAME.dictionary.zip"
  shasum -a 256 "$NAME.dictionary.zip" > SHA256SUMS.txt
)
echo "SUCCESS: $DIST/$NAME.dictionary.zip"
if [[ "${INSTALL:-0}" == 1 ]]; then
  "$ROOT/scripts/install-macos.sh" "$DIST/$NAME.dictionary"
fi
