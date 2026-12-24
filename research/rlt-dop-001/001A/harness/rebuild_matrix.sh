#!/bin/bash
# rebuild_matrix.sh <doppio checkout> <folder with as, ld, objcopy> <new out folder> [<second user>]
#
# Rebuilds the binary five times under different paths, locales, time zones, umasks and, as root with a second user
# named, users. Each upstream call itself makes the binary twice. Exit 0: every rebuild equals the pinned digest.
set -uo pipefail
src=$(realpath "$1") bin=$(realpath "$2") out=$(realpath -m "$3") other=${4:-}
pin=ad803a392c206e5ace44983dac0fac5e2b6b59371b280e47b41e69c58fa17bfa
mkdir "$out" || exit 2
bad=0
row() {
  local id=$1 dir=$2 who=$3; shift 3
  mkdir -p "$dir/tree" && git -C "$src" archive 519cff12133ef034313107a7b46c8822be52f905 checker tools | tar x -C "$dir/tree"
  local run=(env "$@" PATH="$bin:$PATH" bash "$dir/tree/checker/build-start.sh" "$dir/tree/checker/asm" "$dir/made.elf" --layout none)
  if [ "$who" != "$(id -un)" ]; then chown -R "$who" "$dir"; run=(setpriv --reuid "$who" --regid "$(id -g "$who")" --clear-groups "${run[@]}"); fi
  "${run[@]}" > "$out/$id.log" 2>&1; local rc=$?
  local sum; sum=$(sha256sum "$dir/made.elf" 2> /dev/null | cut -d' ' -f1)
  local same=no; cmp -s "$dir/made.elf" "$src/checker/bin/doppio" && same=yes
  printf '%s\t%s\t%s\t%s\texit %s\t%s\tidentical=%s\n' "$id" "$dir" "$who" "$*" "$rc" "${sum:-none}" "$same" | tee -a "$out/matrix.tsv"
  [ "$rc" = 0 ] && [ "$sum" = "$pin" ] && [ "$same" = yes ] || bad=1
}
me=$(id -un)
"$bin/as" --version | head -1 | tee "$out/tools.txt"; "$bin/ld" --version | head -1 | tee -a "$out/tools.txt"
llvm-objdump --version | grep -m1 version | tee -a "$out/tools.txt"; python3 --version | tee -a "$out/tools.txt"
work=$(mktemp -d); chmod 755 "$work"
row M1 "$work/a" "$me" LC_ALL=C.UTF-8
row M2 "$work/another/much longer/path" "$me" LC_ALL=C.UTF-8
row M3 "$work/c" "$me" LC_ALL=C TZ=Asia/Tokyo
( umask 077; row M4 "$work/d" "$me" LC_ALL=POSIX HOME=/nonexistent; exit $bad ) || bad=1
row M5 "$work/e" "${other:-$me}" LC_ALL=C.UTF-8 TZ=America/Denver
[ "$bad" = 0 ] && echo "rebuild-matrix: PASS" || echo "rebuild-matrix: DEVIATION"
exit "$bad"
