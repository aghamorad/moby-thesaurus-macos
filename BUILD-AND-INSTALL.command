#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
INSTALL=1 ./scripts/build-macos.sh
printf '\nPress Return to close this window.\n'
read -r _
