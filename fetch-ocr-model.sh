#!/bin/sh
# Explicit opt-in network request; no document upload. Only the official public model.
set -eu
DIR="${1:-$HOME/.local/share/r-omega/tessdata}"
mkdir -p "$DIR"
test ! -e "$DIR/chi_tra.traineddata" || { echo "Existing model preserved"; exit 1; }
TMP=$(mktemp "$DIR/model.XXXXXX")
trap 'rm -f "$TMP"' EXIT HUP INT TERM
curl --fail --location --max-time 90 --silent --show-error \
  https://raw.githubusercontent.com/tesseract-ocr/tessdata_fast/4.1.0/chi_tra.traineddata -o "$TMP"
printf '%s  %s\n' 529c5b5797d64b126065cd55f2bb4c7fd7b15790798091b1ff259941a829330b "$TMP" | sha256sum -c -
ln "$TMP" "$DIR/chi_tra.traineddata"
echo "Model installed: $DIR"
