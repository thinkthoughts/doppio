#!/bin/bash
# small_gates.sh: gates A6d (100 cases per form) and A6f on a host with about 32 GB. RLT-DOP-001A, HC-001 amendment 002.
#
#   small_gates.sh --work NEW --gate A6d|A6f [--reuse DIR] [--preflight]
#
#   --work DIR       a folder that does not exist yet; everything is written there
#   --reuse DIR      the work folder of a finished hc_accept.sh or vps_accept.sh run without --reuse: its binutils and Lean are read, never changed
#   --reserve-gib N  disk to leave free (default 20)
#   --rehearsal N    A6d with N cases per form, or A6f with a memory limit of N GiB: a test of this script; the result is marked REHEARSAL
#   PYTHON312        names a Python 3.12 or later (A6d only)
#
# One gate per call. Ordinary user. Installs nothing, changes no setting, deletes nothing outside its folder.
# Exit 0: PASS. 1: DEVIATION. 2: the host or a download is not as required. 3: NOT_RUN (a limit was reached, or upstream's script could not run).
# The result stands apart from HC-001, A4 and A5. The reviewer accepts.
set -uo pipefail; umask 022
DOPPIO=519cff12133ef034313107a7b46c8822be52f905 PIN=ad803a392c206e5ace44983dac0fac5e2b6b59371b280e47b41e69c58fa17bfa
CONLECHE=e3f386afa3429c9cae6e8f1280710eb23a120683 KRAKEN=f354d1e3462ad3c6d4c8a66fa336ea7d6ed831e0
LEAN_URL=https://releases.lean-lang.org/lean4/v4.37.0/lean-4.37.0-linux.tar.zst LEAN_SHA=7b808df6098591a7f3ce1d473e7a6d55043683fc9fb35242db744ce871f25a43 LEAN_COMMIT=8ace68f13a4e75a6379035dc8cb6366221ca8c1d
BU_URL=https://ftp.gnu.org/gnu/binutils/binutils-2.41.tar.xz BU_SHA=ae9a5789e23459e59606e6714723f2d3ffc31c03174191ef0d015bdf06007450
here=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd); repo=$(git -C "$here" rev-parse --show-toplevel 2> /dev/null) || { echo "stop: run this from a git checkout"; exit 2; }
work= gate= reuse= reserve=20 pre=0 reh=
stop() { echo "stop: $*"; exit 2; }
while [ $# -gt 0 ]; do case "$1" in --work) work=$2; shift 2 ;; --gate) gate=$2; shift 2 ;; --reuse) reuse=$(realpath "$2"); shift 2 ;; --reserve-gib) reserve=$2; shift 2 ;;
  --rehearsal) reh=$2; shift 2 ;; --preflight) pre=1; shift ;; *) sed -n 2,18p "$0"; exit 2 ;; esac; done
sum() { sha256sum "$1" | cut -d' ' -f1; }
[ -n "$work" ] || stop "--work is needed"
case "$gate" in A6d) limit=12 need=12 ;; A6f) limit=20 need=12 ;; *) stop "--gate is A6d or A6f" ;; esac
floor=3 seconds=14400 cases=100; [ "$gate" != A6d ] || [ -z "$reh" ] || cases=$reh; [ "$gate" != A6f ] || [ -z "$reh" ] || limit=$reh
[ "$(id -u)" != 0 ] || stop "run this as an ordinary user"
[ "$(uname -sm)" = "Linux x86_64" ] || stop "needs Linux on x86-64"
miss=(); for t in git curl python3 gcc g++ make tar xz zstd llvm-objdump sha256sum awk; do command -v $t > /dev/null || miss+=("$t"); done; [ ${#miss[@]} = 0 ] || stop "missing: ${miss[*]}"
py=python3; if [ $gate = A6d ]; then py=${PYTHON312:-python3}; "$py" -c 'import sys; sys.exit(sys.version_info < (3, 12))' 2> /dev/null || stop "A6d needs Python 3.12 or later; name it in PYTHON312"; py=$(command -v "$py"); fi
par=$(realpath -m "$work"); while [ ! -d "$par" ]; do par=$(dirname "$par"); done
mem=$(awk '/MemAvailable/ {print int($2 / 1048576)}' /proc/meminfo) free=$(df -Pk "$par" | awk 'NR == 2 {print int($4 / 1048576)}')
echo "host: $(. /etc/os-release; echo "$PRETTY_NAME"), Linux $(uname -r), $(nproc) threads, $mem GiB memory available, $free GiB disk free"
echo "gate $gate: memory limit $limit GiB, floor $floor GiB, time limit $seconds s, disk $need GiB and a reserve of $reserve${reh:+, REHEARSAL $reh}"
[ -n "$reh" ] || [ "$mem" -ge $((limit + floor)) ] || stop "needs $((limit + floor)) GiB of available memory"
[ "$free" -ge $((need + reserve)) ] || stop "needs $((need + reserve)) GiB free"
git -C "$repo" cat-file -e "$DOPPIO^{commit}" 2> /dev/null || stop "commit $DOPPIO is not in this clone"
[ -z "$(git -C "$repo" status --porcelain -- research)" ] || stop "the research files differ from the commit"
[ ! -e "$work" ] || stop "$work exists"
[ -z "$reuse" ] || { [ -x "$reuse/binutils/bin/as" ] && [ -x "$reuse/lean/bin/lake" ]; } || stop "$reuse holds no binutils and Lean"
echo "preflight: ok"; [ $pre = 0 ] || exit 0

mkdir -p "$work"/{dl,tmp,evidence} && work=$(realpath "$work") || exit 2; ev=$work/evidence src=$work/doppio
export GIT_CONFIG_GLOBAL=$work/gitconfig TMPDIR=$work/tmp PYTHONDONTWRITEBYTECODE=1; unset ELAN_TOOLCHAIN LEAN_PATH LEAN_SRC_PATH; git config --global advice.detachedHead false
fetch() { curl -fsSL --retry 3 -o "$2" "$1" || stop "cannot download $1"; [ "$(sum "$2")" = "$3" ] || stop "$2 has another SHA-256 than registered"; }
if [ -n "$reuse" ]; then bu=$reuse/binutils lean=$reuse/lean; else bu=$work/binutils lean=$work/lean
  fetch $LEAN_URL "$work/dl/lean.tar.zst" $LEAN_SHA; mkdir "$lean"; zstd -dc "$work/dl/lean.tar.zst" | tar x -C "$lean" --strip-components=1 || exit 2
  fetch $BU_URL "$work/dl/bu.tar.xz" $BU_SHA; mkdir -p "$work/bu/build"; tar xf "$work/dl/bu.tar.xz" -C "$work/bu"
  ( cd "$work/bu/build" && ../binutils-2.41/configure --prefix="$bu" --target=x86_64-linux-gnu --program-prefix= --disable-nls --disable-gdb --disable-gprofng --disable-werror --disable-plugins --disable-gold \
      && nice make -j4 MAKEINFO=true && make install MAKEINFO=true ) > "$ev/binutils-build.log" 2>&1 || stop "binutils did not build"
fi
"$bu/bin/as" --version | head -1 | grep -q ' 2\.41$' || stop "binutils is not 2.41"
[ "$("$lean/bin/lean" --version | grep -o 'commit [0-9a-f]*')" = "commit $LEAN_COMMIT" ] || stop "another Lean than 4.37.0 at $LEAN_COMMIT"
git clone -q --no-checkout "$repo" "$src" && git -C "$src" checkout -q --detach $DOPPIO || stop "no scratch clone"
[ "$(sum "$src/checker/bin/doppio")" = $PIN ] || stop "the binary is not the pinned one"
export PATH=$lean/bin:$bu/bin:$PATH; threads=2; [ $gate = A6f ] || threads=8; [ "$threads" -le "$(nproc)" ] || threads=$(nproc); export LEAN_NUM_THREADS=$threads
{ date -u +%FT%TZ; echo "harness commit $(git -C "$repo" rev-parse HEAD)"; echo "script $(sum "$0")"; echo "gate $gate threads=$threads rehearsal=${reh:-no} reuse=${reuse:-no}"; uname -srm; grep PRETTY /etc/os-release; grep -m1 'model name' /proc/cpuinfo; nproc; free -m; df -h "$work" | tail -1
  "$py" --version; as --version | head -1; llvm-objdump --version | grep version; lean --version; } > "$ev/environment.txt" 2>&1
echo "$gate started $(date -u +%FT%TZ)"
run() { python3 -B "$here/vps/limited.py" --mem-gib $limit --floor-gib $floor --seconds $seconds --record "$ev/$gate-resources.json" -- nice "$@" > "$ev/$gate.log" 2>&1; }
state=DEVIATION why=
if [ $gate = A6f ]; then run bash -c 'cd "$1" && bash checker/bytes-layer.sh --check' _ "$src"; rc=$?
  [ $rc != 0 ] || [ "$(tail -1 "$ev/A6f.log")" != "bytes-layer: PASS" ] || { state=PASS why="byte layer generated again and its theorems built"; }
else run env PYTHON="$py" JOBS=$threads bash -c 'cd "$1" && bash checker/forms/test.sh "$2" 1 "$3"' _ "$src" $cases "$work/forms"; rc=$?
  cp "$work/forms"/{FORMS.tsv,processor.tsv,decoder.txt} "$ev/" 2> /dev/null
  [ $rc != 0 ] || why=$(python3 -B - "$ev" $cases "$src/checker/forms/FORMS.tsv" <<'P'
import re, sys
ev, n, pinned = sys.argv[1], int(sys.argv[2]), sys.argv[3]; log = open(ev + "/A6d.log").read(); rows = lambda p: [tuple(x.split("\t")[:2]) for x in open(p).read().splitlines()[1:]]
listed, tested = rows(ev + "/FORMS.tsv"), rows(ev + "/processor.tsv"); bad = []
def need(ok, t): ok or bad.append(t)
need(open(ev + "/FORMS.tsv").read() == open(pinned).read(), "the list of forms is not the pinned one"); need(len(listed) == len(set(listed)) == 171, f"{len(listed)} forms listed, 171 wanted"); need(len(tested) == len(set(tested)) == 170, f"{len(tested)} forms tested, 170 wanted")
need(set(listed) - set(tested) == {("syscall", "-")} and set(tested) <= set(listed), f"the lists differ by {sorted(set(listed) ^ set(tested))[:4]}"); need(re.search(r"^forms_of_binary: \d+ instructions, 171 forms, ", log, re.M), "no line with 171 forms")
need(all(x.split("\t")[2:5] == [str(n), "0", "0"] for x in open(ev + "/processor.tsv").read().splitlines()[1:]), "a form has other counts"); need(re.search(rf"^170 forms, {170 * n} cases: {170 * n} agree, 0 differ, 0 did not run$", log, re.M), "the summary of the cases is another")
need(re.search(rf"^controls: {n} of {n} planted differences reported$", log, re.M), "a planted difference was missed"); m = re.search(r"^decoder test: (\d+) instructions, \d+ bytes: (\d+) agree, 0 differ, (\d+) refused$", log, re.M)
need(m and int(m[1]) == 175 * n and int(m[2]) + int(m[3]) == int(m[1]), "the decoder test counts differently"); need(log.rstrip().split("\n")[-1] == "forms: PASS", "the last line is another")
print("; ".join(bad) if bad else f"171 forms listed, 170 tested, the difference is syscall; {170 * n} cases agree; {n} of {n} planted differences; {m[1]} decoder instructions, {m[3]} refused, 0 differ"); sys.exit(1 if bad else 0)
P
  ) && [ $rc = 0 ] && state=PASS
fi
[ $state = PASS ] || case $rc in 124) state=NOT_RUN why="time limit" ;; 125) state=NOT_RUN why="memory limit of $limit GiB" ;; 126) state=NOT_RUN why="the host's available memory fell under $floor GiB" ;; 0) ;; 137|143|130) state=NOT_RUN why="stopped from outside, exit $rc" ;;
  2) [ $gate = A6d ] && state=NOT_RUN why="upstream's script could not run" || why="exit 2" ;; *) why="exit $rc"; ! grep -q "exited with code 137" "$ev/$gate.log" || { state=NOT_RUN why="the system killed a process, probably for lack of memory"; } ;; esac
for p in con-leche:$CONLECHE Kraken:$KRAKEN; do [ "$(git -C "$src/.lake/packages/${p%%:*}" rev-parse HEAD 2> /dev/null)" = "${p#*:}" ] || { [ $state != PASS ] || { state=DEVIATION why="${p%%:*} is at another commit"; }; }; done
[ "$(sum "$src/checker/bin/doppio")" = $PIN ] && [ -z "$(git -C "$src" status --porcelain --untracked-files=no)" ] || { state=DEVIATION why="the scratch clone changed"; }
[ -z "$reh" ] || state=REHEARSAL-$state
printf '%s\t%s\t%s\n' "$gate" "$state" "$why" | tee "$ev/gate.tsv"; python3 -c 'import json,sys; r=json.load(open(sys.argv[1])); print("peak memory", r["peak_memory_gib"], "GiB,", r["seconds"], "s")' "$ev/$gate-resources.json"
date -u +%FT%TZ > "$ev/finished.txt"; ( cd "$ev" && find . -type f ! -path ./MANIFEST.sha256 -print0 | LC_ALL=C sort -z | xargs -0 sha256sum > MANIFEST.sha256 )
tar --sort=name --mtime=@0 --owner=0 --group=0 --numeric-owner -C "$work" -cf - evidence | gzip -n > "$work/$gate-evidence.tar.gz"
echo "evidence $work/$gate-evidence.tar.gz"; echo "manifest SHA-256 $(sum "$ev/MANIFEST.sha256") files $(wc -l < "$ev/MANIFEST.sha256")"; echo "archive  SHA-256 $(sum "$work/$gate-evidence.tar.gz")"; echo "001A is not accepted by this run. The reviewer decides."
case "$state" in *PASS) exit 0 ;; *DEVIATION) exit 1 ;; *) exit 3 ;; esac
