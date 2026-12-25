#!/bin/bash
# apply.sh <doppio clone> <new folder>: copies upstream's two test programs at the pinned commit, checks their digests, applies the two patches
# and checks the digests of the results. The clone is only read.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); src=$1 out=$2; commit=519cff12133ef034313107a7b46c8822be52f905
mkdir "$out"; git -C "$src" archive $commit checker/start-tests tools/check-planted | tar x -C "$out"
( cd "$out" && sha256sum --quiet -c "$here/ORIGINAL.sha256" && for p in DOP-F13-F15 DOP-F14; do patch -s -p1 < "$here/$p.patch"; done && sha256sum --quiet -c "$here/CORRECTED.sha256" )
echo "corrections: applied to a copy in $out"
