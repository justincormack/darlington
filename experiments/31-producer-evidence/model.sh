#!/bin/sh
set -eu
cd "$(dirname "$0")"
export LEAN_PATH="$(pwd)/../../.lake/e31/model"
mkdir -p "$LEAN_PATH"
prev=../27-representation-optimisation
bitmap=../29-portable-verification/proofs/models
lean --root="$prev" -o "$LEAN_PATH/Models27.olean" "$prev/Models27.lean"
lean --root="$bitmap" -o "$LEAN_PATH/Bitmap.olean" "$bitmap/Bitmap.lean"
lean Model.lean
