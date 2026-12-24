#!/bin/bash
# vps_accept.sh: RLT-DOP-001A, independent small-host acceptance. Runs as an ordinary user on Ubuntu 22.04 x86-64.
#
#   bash research/rlt-dop-001/001A/vps/vps_accept.sh [--work DIR] [--reserve-gib N] [--jobs N] [--preflight] [--forms]
#
#   --work DIR        a folder that does not exist yet (default ~/rlt-dop-001a-<time>). Everything is written there.
#   --reserve-gib N   disk to leave free after the run (default 20)
#   --jobs N          build threads (default 2)
#   --preflight       check the host, write nothing outside DIR, and stop
#   --forms           also run upstream's processor and decoder test; needs Python 3.12+ named in PYTHON312, and hours
#
# Covers A1, A2, A3 and A6a-A6e. The proof replay (A4, A5) and the Mathlib run (A7) are outside this script and are
# reported OUTSTANDING. It needs no root, installs nothing on the system, changes no upstream file, and deletes nothing.
# Exit 0: every component run here passed. 1: a deviation. 2: the host or a download is not as required.
set -uo pipefail
umask 022
DOPPIO=519cff12133ef034313107a7b46c8822be52f905
CONLECHE=e3f386afa3429c9cae6e8f1280710eb23a120683
PIN=ad803a392c206e5ace44983dac0fac5e2b6b59371b280e47b41e69c58fa17bfa
BU_URL=https://ftp.gnu.org/gnu/binutils/binutils-2.41.tar.xz
BU_SHA=ae9a5789e23459e59606e6714723f2d3ffc31c03174191ef0d015bdf06007450
LEAN_URL=https://releases.lean-lang.org/lean4/v4.37.0/lean-4.37.0-linux.tar.zst
LEAN_SHA=7b808df6098591a7f3ce1d473e7a6d55043683fc9fb35242db744ce871f25a43
ARENA_URL=https://arena.lean-lang.org/round/2026-12/lean-arena-tests.tar.gz
ARENA_SHA=9eed60df0425cd93b7b672c507441d21734119e40ea448f524046a93ad7354d2
NEED_GIB=9
here=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
repo=$(git -C "$here" rev-parse --show-toplevel 2> /dev/null) || { echo "stop: run this from a git checkout"; exit 2; }
work=$HOME/rlt-dop-001a-$(date +%Y%m%d-%H%M%S) reserve=20 jobs=2 pre=0 forms=0
while [ $# -gt 0 ]; do
  case "$1" in
    --work) work=$2; shift 2 ;; --reserve-gib) reserve=$2; shift 2 ;; --jobs) jobs=$2; shift 2 ;;
    --preflight) pre=1; shift ;; --forms) forms=1; shift ;; *) sed -n 2,18p "$0"; exit 2 ;;
  esac
done
stop() { echo "stop: $*"; exit 2; }

# ---- preflight
[ "$(id -u)" != 0 ] || stop "run this as an ordinary user, not root"
[ "$(uname -sm)" = "Linux x86_64" ] || stop "needs Linux on x86-64"
miss=()
for t in git curl python3 gcc g++ make tar xz zstd as ld objcopy llvm-objdump sha256sum find awk timeout; do command -v $t > /dev/null || miss+=("$t"); done
[ ${#miss[@]} = 0 ] || stop "missing: ${miss[*]}. On Ubuntu 22.04 an administrator can install: git curl python3 gcc g++ make xz-utils zstd binutils llvm"
python3 -c 'import sys; sys.exit(sys.version_info < (3, 10, 7))' || stop "needs Python 3.10.7 or later"
mem=$(awk '/MemAvailable/ {print int($2 / 1048576)}' /proc/meminfo); swap=$(awk '/SwapFree/ {print int($2 / 1048576)}' /proc/meminfo)
par=$(dirname "$(realpath -m "$work")"); mkdir -p "$par" || exit 2
free=$(df -Pk "$par" | awk 'NR == 2 {print int($4 / 1048576)}')
oc=$(cat /proc/sys/vm/overcommit_memory); mfd=$(cat /proc/sys/vm/memfd_noexec 2> /dev/null || echo 0)
echo "host: $(. /etc/os-release; echo "$PRETTY_NAME"), Linux $(uname -r), $(nproc) threads"
echo "memory available $mem GiB, swap free $swap GiB, disk free $free GiB in $par (this run needs about $NEED_GIB, reserve $reserve)"
[ "$mem" -ge 6 ] || stop "needs 6 GiB of available memory"
[ "$free" -ge $((NEED_GIB + reserve)) ] || stop "needs $((NEED_GIB + reserve)) GiB free. Free some space, or lower --reserve-gib deliberately"
[ "$oc" != 2 ] || stop "vm.overcommit_memory is 2; Doppio reserves about 42 GiB of address space"
[ "$mfd" -lt 2 ] || stop "vm.memfd_noexec is $mfd; the protected mode runs programs from sealed memory files"
[ "$(ulimit -v)" = unlimited ] || stop "ulimit -v is set"
git -C "$repo" cat-file -e "$DOPPIO^{commit}" 2> /dev/null || stop "commit $DOPPIO is not in this clone; clone the whole branch without --depth"
[ -z "$(git -C "$repo" status --porcelain -- "$here")" ] || stop "the files of $here differ from the commit"
[ ! -e "$work" ] || stop "$work exists"
echo "preflight: ok"
[ $pre = 0 ] || exit 0

mkdir -p "$work"/{dl,evidence} && work=$(realpath "$work") || exit 2
ev=$work/evidence bad=0
export GIT_CONFIG_GLOBAL=$work/gitconfig TMPDIR=$work/tmp ELAN_TOOLCHAIN= ; mkdir "$TMPDIR"; unset ELAN_TOOLCHAIN LEAN_PATH LEAN_SRC_PATH
git config --global user.name rlt; git config --global user.email rlt@localhost; git config --global advice.detachedHead false
gate() { printf '%s\t%s\t%s\n' "$1" "$2" "$3" | tee -a "$ev/gates.tsv"; [ "$2" != DEVIATION ] || bad=1; }
sum() { sha256sum "$1" | cut -d' ' -f1; }
fetch() { curl -fsSL --retry 3 -o "$2" "$1" || stop "cannot download $1"; [ "$(sum "$2")" = "$3" ] || stop "$2 has another SHA-256 than registered"; }
seconds() { awk -v s="$1" 'BEGIN {print systime() - s}' 2> /dev/null || echo "?"; }
{ date -u +%FT%TZ; echo "harness commit $(git -C "$repo" rev-parse HEAD)"; uname -a; cat /etc/os-release; grep -m1 'model name' /proc/cpuinfo; nproc; free -m; df -h "$work"
  python3 --version; llvm-objdump --version | grep -m1 version; as --version | head -1; gcc --version | head -1; git --version; grep -E 'TracerPid|Seccomp' /proc/self/status; } > "$ev/environment.txt" 2>&1

# ---- A1
src=$work/doppio
git clone -q --no-checkout "$repo" "$src" && git -C "$src" checkout -q --detach "$DOPPIO" || stop "cannot make the scratch clone"
bin=$src/checker/bin/doppio
{ echo "file    $(sum "$bin")"; echo "conf    $(awk '$1 == "sha256" {print $2}' "$src/check.conf")"
  echo "theorem $(grep -oE '_root_.Doppio.binary 0x[0-9a-f]{64}' "$src/Doppio/Headline.lean" | sed 's/.*0x//')"; } > "$ev/A1-identity.txt"
[ "$(grep -c "$PIN" "$ev/A1-identity.txt")" = 3 ] && gate A1 PASS "file, check.conf and theorem text agree" || gate A1 DEVIATION "see A1-identity.txt"

# ---- A2, A3
echo "binutils 2.41: download and build"
fetch $BU_URL "$work/dl/binutils.tar.xz" $BU_SHA
mkdir "$work/bu" && tar xf "$work/dl/binutils.tar.xz" -C "$work/bu" && mkdir "$work/bu/build" || exit 2
( cd "$work/bu/build" && ../binutils-2.41/configure --prefix="$work/binutils" --target=x86_64-linux-gnu --program-prefix= --disable-nls --disable-gdb \
    --disable-gprofng --disable-werror --disable-plugins --disable-gold && nice make -j"$jobs" MAKEINFO=true && make install MAKEINFO=true ) \
  > "$ev/binutils-build.log" 2>&1 || stop "binutils did not build, see $ev/binutils-build.log"
if nice bash "$here/harness/rebuild_matrix.sh" "$src" "$work/binutils/bin" "$ev/A3-matrix"; then
  gate A2 PASS "byte-identical with binutils 2.41"; gate A3-this-host PASS "5 rebuilds, one digest"
else gate A2 DEVIATION "see A3-matrix"; gate A3-this-host DEVIATION "see A3-matrix"; fi
sys=$work/sysbin; mkdir "$sys"; for t in as ld objcopy; do ln -s "$(command -v $t)" "$sys/$t"; done
nice bash "$here/harness/rebuild_matrix.sh" "$src" "$sys" "$ev/B03-system-binutils" > /dev/null && m=identical || m="not identical, or the build refused"
gate B03 INFO "system $(as --version | head -1 | grep -oE '[0-9.]+$'): $m"

# ---- Lean and con-leche
echo "Lean 4.37.0: download; con-leche: build (about 10 minutes on 2 threads)"
fetch $LEAN_URL "$work/dl/lean.tar.zst" $LEAN_SHA
mkdir "$work/lean" && zstd -dc "$work/dl/lean.tar.zst" | tar x -C "$work/lean" --strip-components=1 || exit 2
export PATH=$work/lean/bin:$PATH LEAN_NUM_THREADS=$jobs
( cd "$src" && nice lake build @con-leche/con-leche ) > "$ev/con-leche-build.log" 2>&1 || stop "con-leche did not build, see $ev/con-leche-build.log"
pk=$src/.lake/packages/con-leche cl=$pk/.lake/build/bin/con-leche
[ "$(git -C "$pk" rev-parse HEAD)" = $CONLECHE ] || stop "con-leche is at another commit"
echo "con-leche executable $(sum "$cl")" | tee -a "$ev/environment.txt"

# ---- A6
fetch $ARENA_URL "$work/dl/arena.tar.gz" $ARENA_SHA
mkdir "$work/arena" && tar xzf "$work/dl/arena.tar.gz" -C "$work/arena" || exit 2
( cd "$src" && python3 .github/scripts/check-arena.py checker/bin/doppio "$work/dl/arena.tar.gz" ) > "$ev/A6a-arena.txt" 2>&1 \
  && gate A6a PASS "$(tail -1 "$ev/A6a-arena.txt")" || gate A6a DEVIATION "see A6a-arena.txt"
bash "$src/checker/start-tests/build.sh" "$work/tools" || stop "the start-test tools did not build"
python3 -B "$here/harness/run_controls.py" --doppio "$bin" --con-leche "$cl" --con-leche-pin "$(sum "$cl")" --fixtures "$pk/tests/e2e" \
  --filter "$work/tools/filter" --arena "$work/arena" --out "$ev/A6b-controls" > "$ev/A6b.txt" 2>&1; rc=$?
if [ $rc = 0 ] && grep -A1 'soft deviations' "$ev/A6b.txt" | grep -q none; then gate A6b PASS "frozen controls and arena, sealed inputs"
elif [ $rc = 0 ]; then gate A6b DEVIATION "soft deviations only, see A6b.txt"; else gate A6b DEVIATION "see A6b.txt"; fi
c=PASS   # one group at a time: some of them use several GiB
for g in answers cmdline kinds,entry short,filter replace,errors sizes; do
  python3 -I -B "$src/checker/start-tests/run.py" --bin "$bin" --tools "$work/tools" --exports "$pk/tests/e2e" --out "$work/st-$g" --groups "$g" \
    --seed 1 --jobs 2 > "$ev/A6c-$g.log" 2>&1 || c=DEVIATION
done
gate A6c $c "$(cat "$ev"/A6c-*.log | grep -cE '^start-tests: PASS') of 6 groups passed"
( cd "$src" && python3 -I -B tools/check-planted/planted.py "$work/planted" --check check.sh --doppio checker/bin/doppio --packages .lake/packages ) \
  > "$ev/A6e-planted.log" 2>&1 && gate A6e PASS "$(tail -1 "$ev/A6e-planted.log")" || gate A6e DEVIATION "$(tail -1 "$ev/A6e-planted.log" | cut -c1-200)"
if [ $forms = 1 ] && command -v "${PYTHON312:-none}" > /dev/null; then
  ( cd "$src" && PATH=$work/binutils/bin:$PATH PYTHON=$PYTHON312 nice bash checker/forms/test.sh 100 1 "$work/forms" ) > "$ev/A6d-forms.log" 2>&1 \
    && gate A6d PASS "$(tail -1 "$ev/A6d-forms.log")" || gate A6d DEVIATION "see A6d-forms.log"
else gate A6d NOT_RUN "needs --forms and PYTHON312"; fi
gate A6f OUTSTANDING "byte layer needs the full build"
gate A4 OUTSTANDING "proof replay needs the larger host"
gate A5 OUTSTANDING "Lean kernel on the export needs the larger host"
gate A7 OUTSTANDING "Mathlib export is not made here"
[ "$(sum "$bin")" = $PIN ] && [ -z "$(git -C "$src" status --porcelain --untracked-files=no)" ] && gate UPSTREAM PASS "scratch clone unchanged" \
  || gate UPSTREAM DEVIATION "the scratch clone changed"

# ---- seal
date -u +%FT%TZ > "$ev/finished.txt"; du -sh "$work" > "$ev/disk-used.txt" 2>&1
( cd "$ev" && find . -type f ! -name MANIFEST.sha256 -print0 | LC_ALL=C sort -z | xargs -0 sha256sum > MANIFEST.sha256 )
tar --sort=name --mtime=@0 --owner=0 --group=0 --numeric-owner -C "$work" -cf - evidence | gzip -n > "$work/rlt-dop-001a-evidence.tar.gz"
echo; echo "001A is not accepted by this run: A4 and A5 stay outstanding."
echo "evidence: $work/rlt-dop-001a-evidence.tar.gz"
echo "manifest SHA-256: $(sum "$ev/MANIFEST.sha256")"
echo "archive  SHA-256: $(sum "$work/rlt-dop-001a-evidence.tar.gz")"
echo "Copy the archive and note both digests. The work folder ($(cut -f1 "$ev/disk-used.txt")) can then be removed by hand."
exit $bad
