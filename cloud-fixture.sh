#!/bin/sh
# Candidate, NOT activated. No source upload, no token inspection.
# Usage: sh cloud-fixture.sh download RUN_ID EXPECTED_40_HEX_COMMIT NEW_DIRECTORY
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
test "$#" -eq 4 && test "$1" = download || { echo "Only explicit fixture download is implemented; cloud upload/trigger disabled." >&2; exit 2; }
RUN=$2; EXPECT=$3; OUT=$4
case "$RUN" in *[!0-9]*|'') exit 2;; esac
case "$EXPECT" in *[!0-9a-f]*|'') exit 2;; esac
test "${#EXPECT}" -eq 40
test ! -e "$OUT" && test ! -L "$OUT"
# gh auth is user-managed; do not echo tokens.
DATA=$(gh run view "$RUN" --repo letsgo0226/R-Omega --json conclusion,headBranch,headSha,workflowName)
python3 -c 'import json,sys; r=json.loads(sys.argv[1]); assert r["conclusion"]=="success" and r["headBranch"]=="r-omega-st01" and r["headSha"]==sys.argv[2] and r["workflowName"]=="R-Omega public original fixture"' "$DATA" "$EXPECT"
mkdir -m 700 "$OUT"
gh run download "$RUN" --repo letsgo0226/R-Omega --name r-omega-fixture --dir "$OUT"
python3 "$ROOT/engine/verify_artifact.py" "$OUT"
