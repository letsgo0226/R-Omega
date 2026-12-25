#!/bin/sh
# Explicit public model download only; never upload documents, never overwrite.
set -eu
DEST=${1:-"$HOME/.local/share/r-omega/melo"}
test ! -e "$DEST" && test ! -L "$DEST" || { echo "Existing directory preserved" >&2; exit 1; }
PARENT=$(dirname -- "$DEST")
mkdir -p "$PARENT"
TMP=$(mktemp -d "$PARENT/.melo.XXXXXX")
trap 'rm -rf "$TMP"' EXIT HUP INT TERM
curl --fail --location --max-time 180 --max-filesize 400000000 --silent --show-error \
 https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/vits-melo-tts-zh_en.tar.bz2 -o "$TMP/model.tar.bz2"
printf '%s  %s\n' 826530766943389dad1512371db97997f51676922039268178105d79b5db8217 "$TMP/model.tar.bz2" | sha256sum -c -
python3 - "$TMP" "$DEST" <<'PY'
import pathlib,sys,tarfile,shutil
p=pathlib.Path(sys.argv[1]);d=pathlib.Path(sys.argv[2])
with tarfile.open(p/"model.tar.bz2","r:bz2") as z:
 files=z.getmembers()
 if not(len(files)<100 and sum(x.size for x in files)<400000000 and all(x.isfile() or x.isdir() for x in files) and all(x.name=="vits-melo-tts-zh_en" or x.name.startswith("vits-melo-tts-zh_en/") for x in files)):raise SystemExit("Invalid model archive")
 z.extractall(p,filter="data")
d.mkdir(mode=0o700)
for f in (p/"vits-melo-tts-zh_en").iterdir():
 if f.is_dir():shutil.copytree(f,d/f.name)
 else:shutil.copyfile(f,d/f.name)
PY
echo "Verified model installed: $DEST"
