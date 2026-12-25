#!/bin/bash
# replay.sh: RLT-DOP-001A3, the full soundness replay (gates A4, A5, A6f). PREPARED, NOT YET RUN at full size.
#
#   bash research/rlt-dop-001/001A/replay/replay.sh --work DIR [--threads N] [--workers N] [--preflight]
#
#   --threads N   Lean files compiled at once (default 16)      --workers N   con-leche workers (default 8)
#
# For a temporary Linux x86-64 host with 96 GiB RAM or more, as an ordinary user. See REPLAY-PLAN.md.
# Exit 0: A4 and A5 hold. 1: a gate deviates. 2: the host or a download is not as required.
set -uo pipefail
umask 022
DOPPIO=519cff12133ef034313107a7b46c8822be52f905
LEAN_URL=https://releases.lean-lang.org/lean4/v4.37.0/lean-4.37.0-linux.tar.zst
LEAN_SHA=7b808df6098591a7f3ce1d473e7a6d55043683fc9fb35242db744ce871f25a43
here=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd); repo=$(git -C "$here" rev-parse --show-toplevel) || exit 2
work= threads=16 workers=8 pre=0
while [ $# -gt 0 ]; do
  case "$1" in --work) work=$2; shift 2 ;; --threads) threads=$2; shift 2 ;; --workers) workers=$2; shift 2 ;; --preflight) pre=1; shift ;; *) sed -n 2,11p "$0"; exit 2 ;; esac
done
stop() { echo "stop: $*"; exit 2; }
[ -n "$work" ] || stop "--work is needed"
[ "$(id -u)" != 0 ] || stop "run this as an ordinary user"
for t in git curl python3 zstd tar sha256sum gzip setsid; do command -v $t > /dev/null || stop "missing: $t"; done
mem=$(awk '/MemAvailable/ {print int($2 / 1048576)}' /proc/meminfo); par=$(dirname "$(realpath -m "$work")"); mkdir -p "$par"
free=$(df -Pk "$par" | awk 'NR == 2 {print int($4 / 1048576)}')
echo "$(nproc) threads, $mem GiB memory available, $free GiB disk free"
[ "$mem" -ge 88 ] || stop "needs about 88 GiB available (a 96 GiB host)"
[ "$free" -ge 140 ] || stop "needs 140 GiB free"
[ "$(cat /proc/sys/vm/overcommit_memory)" != 2 ] || stop "vm.overcommit_memory is 2"
[ "$(cat /proc/sys/vm/memfd_noexec 2> /dev/null || echo 0)" -lt 2 ] || stop "vm.memfd_noexec forbids sealed programs"
[ ! -e "$work" ] || stop "$work exists"
echo "preflight: ok"; [ $pre = 0 ] || exit 0

mkdir -p "$work/evidence"; work=$(realpath "$work"); ev=$work/evidence bad=0
export TMPDIR=$work/tmp; mkdir "$TMPDIR"; unset ELAN_TOOLCHAIN LEAN_PATH LEAN_SRC_PATH
gate() { printf '%s\t%s\t%s\n' "$1" "$2" "$3" | tee -a "$ev/gates.tsv"; [ "$2" = PASS ] || bad=1; }
{ date -u +%FT%TZ; git -C "$repo" rev-parse HEAD; uname -a; cat /etc/os-release; lscpu; free -m; df -h "$work"; python3 --version; grep . /proc/sys/vm/{mmap_rnd_bits,overcommit_memory,max_map_count} /proc/sys/kernel/randomize_va_space; } > "$ev/environment.txt" 2>&1
curl -fsSL --retry 3 -o "$work/lean.tar.zst" $LEAN_URL && [ "$(sha256sum < "$work/lean.tar.zst" | cut -d' ' -f1)" = $LEAN_SHA ] || stop "Lean is not the registered file"
mkdir "$work/lean" && zstd -dc "$work/lean.tar.zst" | tar x -C "$work/lean" --strip-components=1 || exit 2
export PATH=$work/lean/bin:$PATH
( cd "$work/lean/bin" && sha256sum lean lake leanexport leanchecker ) > "$ev/lean-tools.sha256"
src=$work/doppio; git clone -q --no-checkout "$repo" "$src" && git -C "$src" checkout -q --detach $DOPPIO || stop "no scratch clone"

# before hours of building: does this host grant Doppio its default reservation (about 42 GiB of address space)?
python3 -B "$here/replay/replay_check.py" doppio "$src/checker/bin/doppio" "$here/inputs/rlt_target.ndjson" "$ev/allocation-check.json" 120 rlt_target \
  > "$ev/allocation-check.log" 2>&1 || stop "Doppio did not accept the small file here, see $ev/allocation-check.log (DOP-F13)"

# memory and disk, every 10 seconds, until the end
( while sleep 10; do echo "$(date +%s) $(awk '/MemAvailable/ {print $2}' /proc/meminfo) $(df -Pk "$work" | awk 'NR == 2 {print $4}')"; done ) > "$ev/usage.txt" & mon=$!
trap 'kill $mon 2> /dev/null' EXIT

t0=$(date +%s)
( cd "$src" && LEAN_NUM_THREADS=$threads ./check.sh --jobs="$workers" --lean-kernel --out="$work/check" ) > "$ev/check.log" 2>&1; rc=$?
echo "check.sh exit $rc after $(( $(date +%s) - t0 )) s" | tee "$ev/check.exit"
cp "$work"/check/*.log "$work"/check/*.err "$work"/check/*.txt "$work"/check/*.tsv "$work"/check/*.lean "$ev/" 2> /dev/null
x=$work/check/headline.ndjson
if [ $rc = 0 ] && tail -1 "$ev/check.log" | grep -q '^CHECKED: Doppio.sound, and the additional theorem Doppio.safe (built from nothing; axioms Classical.choice Quot.sound propext;'
then a4=PASS; else a4=DEVIATION; fi
# our own reading of the export, and our own run of Doppio on a sealed copy
python3 -B "$here/replay/replay_check.py" inventory "$x" "$ev/export-inventory.json" Doppio.sound Doppio.safe > "$ev/inventory.log" 2>&1 || a4=DEVIATION
python3 -B "$here/replay/replay_check.py" doppio "$src/checker/bin/doppio" "$x" "$ev/doppio-sealed.json" 7200 Doppio.sound Doppio.safe > "$ev/doppio-sealed.log" 2>&1
gate A4-doppio-self-check "$([ $? = 0 ] && echo PASS || echo DEVIATION)" "corroboration only: the theorem under test"
gate A4 $a4 "check.sh exit $rc; statement in theorem.log, axioms in export-inventory.json"
grep -q '^check: 8 Lean kernel on the export: exit 0' "$ev/check.log" && gate A5 PASS "leanchecker accepts the export" || gate A5 DEVIATION "see check.log"
( cd "$src" && bash checker/bytes-layer.sh --check ) > "$ev/A6f-bytes-layer.log" 2>&1; grep -q '^bytes-layer: PASS' "$ev/A6f-bytes-layer.log" \
  && gate A6f PASS "generated byte layer reproduced" || gate A6f DEVIATION "see A6f-bytes-layer.log"
kill $mon 2> /dev/null
awk 'NR == 1 {m = $2; d0 = $3; d = $3} {if ($2 < m) m = $2; if ($3 < d) d = $3} END {printf "lowest memory available %.1f GiB; disk used at peak %.1f GiB\n", m / 1048576, (d0 - d) / 1048576}' "$ev/usage.txt" | tee "$ev/peaks.txt"
( cd "$ev" && find . -type f ! -name MANIFEST.sha256 -print0 | LC_ALL=C sort -z | xargs -0 sha256sum > MANIFEST.sha256 )
tar --sort=name --mtime=@0 --owner=0 --group=0 --numeric-owner -C "$work" -cf - evidence | gzip -n > "$work/rlt-dop-001a-replay.tar.gz"
echo "manifest SHA-256: $(sha256sum < "$ev/MANIFEST.sha256" | cut -d' ' -f1)"
echo "Keep $work/rlt-dop-001a-replay.tar.gz. The export ($(stat -c %s "$x" 2> /dev/null) bytes) stays at $x; its digest is in export-inventory.json."
exit $bad
