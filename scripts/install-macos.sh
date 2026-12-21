#!/bin/bash
set -euo pipefail
if [[ "$(uname -s)" != Darwin ]]; then echo 'Requires macOS.' >&2; exit 2; fi
BUNDLE="${1:?Pass the path to Moby Thesaurus II.dictionary}"
if [[ ! -d "$BUNDLE" || "${BUNDLE##*/}" != 'Moby Thesaurus II.dictionary' ]]; then
  echo 'ERROR: Expected a compiled Moby Thesaurus II.dictionary bundle.' >&2; exit 2
fi
for artifact in Body.data KeyText.index EntryID.index; do
  find "$BUNDLE" -name "$artifact" -type f -print -quit | grep -q . || {
    echo "ERROR: Not a compiled Apple Dictionary bundle (missing $artifact)." >&2; exit 1
  }
done
DEST="$HOME/Library/Dictionaries/Moby Thesaurus II.dictionary"
mkdir -p "$(dirname "$DEST")" "$HOME/.Trash"
if [[ -e "$DEST" ]]; then
  BACKUP="$HOME/.Trash/Moby Thesaurus II.dictionary.$(date +%Y%m%d-%H%M%S)"
  echo "Moving existing bundle to Trash: $BACKUP"
  mv "$DEST" "$BACKUP"
fi
ditto "$BUNDLE" "$DEST"
touch "$HOME/Library/Dictionaries"
open -a Dictionary
echo 'Installed. Open Dictionary > Settings, then enable “Moby Thesaurus II”.'
