#!/bin/sh
# Installs from this inspected package only; no network or credentials.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
DEST="$HOME/.local/lib/r-omega-st01"
BIN="$HOME/.local/bin/G-read"
test ! -e "$DEST" && test ! -e "$BIN" && test ! -L "$BIN" || { echo "Existing install preserved." >&2; exit 1; }
cd "$ROOT"
printf '%s  %s\n' 94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a core/G-Omega.sh | sha256sum -c -
test "$(wc -c < core/G-Omega.sh)" -eq 1317
mkdir -p "$HOME/.local/lib" "$HOME/.local/bin"
mkdir "$DEST"
mkdir "$DEST/core" "$DEST/engine"
cp core/G-Omega.sh "$DEST/core/"
cp engine/read.py engine/melo.py engine/melo-model.json "$DEST/engine/"
cp G-read "$DEST/"
chmod 700 "$DEST/G-read"
(umask 077; set -C; cat > "$BIN" <<'EOF'
#!/bin/sh
exec "$HOME/.local/lib/r-omega-st01/G-read" "$@"
EOF
)
chmod 700 "$BIN"
echo 'Installed local-only G-read. Add $HOME/.local/bin to PATH.'
