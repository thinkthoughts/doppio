#!/bin/bash
# hc_accept.sh: RLT-DOP-001A-HC-001 from a clean clone, as an ordinary user, on Linux x86-64. See RUN.md.
#
#   bash research/rlt-dop-001/001A/HC-001/vps/hc_accept.sh --work DIR [--reuse DIR] [--bits N] [--jobs N] [--reserve-gib N] [--preflight]
#
#   --work DIR        a folder that does not exist yet; everything is written there
#   --reuse DIR       the work folder of an earlier 001A run (vps_accept.sh). Its binutils, Lean, con-leche and downloads are read, never
#                     changed, and each is checked by digest or version first
#   --bits N          the host's vm.mmap_rnd_bits, which ordinary users cannot read (sudo sysctl vm.mmap_rnd_bits). Default: unknown, and the
#                     two controls that need it are NOT_RUN
#   --reserve-gib N   disk to leave free (default 20)
#
# It changes no system setting, installs nothing on the system, deletes nothing outside its own temporary folders, and provisions nothing.
# Exit 0: every step ended as registered for a small host (RUN.md): PROOF and CORRESPONDENCE stay INCONCLUSIVE. 1: a deviation.
# 2: the host or a download is not as required. An exit 0 is no acceptance: the reviewer accepts.
set -uo pipefail
umask 022
DOPPIO=519cff12133ef034313107a7b46c8822be52f905 PIN=ad803a392c206e5ace44983dac0fac5e2b6b59371b280e47b41e69c58fa17bfa
CONLECHE=e3f386afa3429c9cae6e8f1280710eb23a120683 CL_SHA=0ff311dafa24cf878936db13522187dbd97c9bad90a9649bcc91badf4a30d61e
CORPUS=bc99fe44a2af56c687575a181ef5f603d6d13f1cbb2c979a044c01a30a0e5e29
BU_URL=https://ftp.gnu.org/gnu/binutils/binutils-2.41.tar.xz BU_SHA=ae9a5789e23459e59606e6714723f2d3ffc31c03174191ef0d015bdf06007450
LEAN_URL=https://releases.lean-lang.org/lean4/v4.37.0/lean-4.37.0-linux.tar.zst LEAN_SHA=7b808df6098591a7f3ce1d473e7a6d55043683fc9fb35242db744ce871f25a43
ARENA_URL=https://arena.lean-lang.org/round/2026-12/lean-arena-tests.tar.gz ARENA_SHA=9eed60df0425cd93b7b672c507441d21734119e40ea448f524046a93ad7354d2
here=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd); repo=$(git -C "$here" rev-parse --show-toplevel 2> /dev/null) || { echo "stop: run this from a git checkout"; exit 2; }
work= reuse= bits= jobs=2 reserve=20 pre=0
while [ $# -gt 0 ]; do case "$1" in
  --work) work=$2; shift 2 ;; --reuse) reuse=$(realpath "$2"); shift 2 ;; --bits) bits=$2; shift 2 ;; --jobs) jobs=$2; shift 2 ;;
  --reserve-gib) reserve=$2; shift 2 ;; --preflight) pre=1; shift ;; *) sed -n 2,19p "$0"; exit 2 ;; esac; done
stop() { echo "stop: $*"; exit 2; }
sum() { sha256sum "$1" | cut -d' ' -f1; }
[ -n "$work" ] || stop "--work is needed"
[ "$(id -u)" != 0 ] || stop "run this as an ordinary user"
[ "$(uname -sm)" = "Linux x86_64" ] || stop "needs Linux on x86-64"
miss=(); for t in git curl python3 gcc g++ make tar xz zstd patch objcopy llvm-objdump ldd sha256sum awk; do command -v $t > /dev/null || miss+=("$t"); done
[ ${#miss[@]} = 0 ] || stop "missing: ${miss[*]}"
python3 -c 'import sys; sys.exit(sys.version_info < (3, 10, 7))' || stop "needs Python 3.10.7 or later"
par=$(realpath -m "$work"); while [ ! -d "$par" ]; do par=$(dirname "$par"); done
mem=$(awk '/MemAvailable/ {print int($2 / 1048576)}' /proc/meminfo) free=$(df -Pk "$par" | awk 'NR == 2 {print int($4 / 1048576)}') need=14; [ -z "$reuse" ] || need=6
echo "host: $(. /etc/os-release; echo "$PRETTY_NAME"), Linux $(uname -r), $(nproc) threads, $mem GiB memory available, $free GiB disk free (needs $need, reserve $reserve)"
[ "$mem" -ge 7 ] || stop "needs 7 GiB of available memory: con-leche takes 5.7 GiB on one input"
[ "$free" -ge $((need + reserve)) ] || stop "needs $((need + reserve)) GiB free"
[ "$(cat /proc/sys/vm/overcommit_memory)" != 2 ] || stop "vm.overcommit_memory is 2"
[ "$(cat /proc/sys/vm/memfd_noexec 2> /dev/null || echo 0)" -lt 2 ] || stop "vm.memfd_noexec forbids sealed programs"
[ "$(ulimit -v)" = unlimited ] || stop "ulimit -v is set"
git -C "$repo" cat-file -e "$DOPPIO^{commit}" 2> /dev/null || stop "commit $DOPPIO is not in this clone; clone without --depth"
[ -z "$(git -C "$repo" status --porcelain -- research)" ] || stop "the research files differ from the commit"
[ ! -e "$work" ] || stop "$work exists"
[ -z "$reuse" ] || [ -x "$reuse/binutils/bin/as" ] && [ -z "$reuse" -o -x "$reuse/lean/bin/lake" ] || stop "$reuse is no finished 001A work folder"
echo "preflight: ok"; [ $pre = 0 ] || exit 0

mkdir -p "$work"/{dl,tmp,evidence} && work=$(realpath "$work") || exit 2
ev=$work/evidence bad=0
export GIT_CONFIG_GLOBAL=$work/gitconfig TMPDIR=$work/tmp PYTHONDONTWRITEBYTECODE=1; unset ELAN_TOOLCHAIN LEAN_PATH LEAN_SRC_PATH
git config --global user.name rlt; git config --global user.email rlt@localhost; git config --global advice.detachedHead false
[ -z "$reuse" ] || git config --global --add safe.directory "$reuse/doppio/.lake/packages/con-leche"
step() { printf '%s\t%s\t%s\n' "$1" "$2" "$3" | tee -a "$ev/steps.tsv"; [ "$2" != DEVIATION ] || bad=1; }
fetch() { if [ -n "$reuse" ] && [ -f "$reuse/dl/$4" ] && [ "$(sum "$reuse/dl/$4")" = "$3" ]; then ln -s "$reuse/dl/$4" "$2"; return; fi
  curl -fsSL --retry 3 -o "$2" "$1" || stop "cannot download $1"; [ "$(sum "$2")" = "$3" ] || stop "$2 has another SHA-256 than registered"; }
{ date -u +%FT%TZ; echo "harness commit $(git -C "$repo" rev-parse HEAD)"; echo "reuse ${reuse:-no}"; echo "bits given ${bits:-none}"; uname -srm; grep PRETTY /etc/os-release; grep -m1 'model name' /proc/cpuinfo; nproc; free -m; df -h "$work" | tail -1
  python3 --version; gcc --version | head -1; git --version; grep . /proc/sys/vm/overcommit_memory /proc/sys/kernel/randomize_va_space; } > "$ev/environment.txt" 2>&1

src=$work/doppio; git clone -q --no-checkout "$repo" "$src" && git -C "$src" checkout -q --detach $DOPPIO || stop "no scratch clone"
bin=$src/checker/bin/doppio; [ "$(sum "$bin")" = $PIN ] || stop "the committed binary is not the pinned one"
plain=$work/plain; mkdir "$plain"; git -C "$src" archive $DOPPIO checker tools | tar x -C "$plain"
if [ -n "$reuse" ]; then bu=$reuse/binutils lean=$reuse/lean pk=$reuse/doppio/.lake/packages
  [ "$("$lean/bin/lean" --version | grep -o 'commit [0-9a-f]*')" = "commit 8ace68f13a4e75a6379035dc8cb6366221ca8c1d" ] || stop "$lean is another Lean"
else bu=$work/binutils lean=$work/lean pk=$src/.lake/packages
  fetch $BU_URL "$work/dl/binutils.tar.xz" $BU_SHA binutils.tar.xz; mkdir -p "$work/bu/build" "$lean"; tar xf "$work/dl/binutils.tar.xz" -C "$work/bu"
  ( cd "$work/bu/build" && ../binutils-2.41/configure --prefix="$bu" --target=x86_64-linux-gnu --program-prefix= --disable-nls --disable-gdb --disable-gprofng --disable-werror \
      --disable-plugins --disable-gold && nice make -j"$jobs" MAKEINFO=true && make install MAKEINFO=true ) > "$ev/binutils-build.log" 2>&1 || stop "binutils did not build"
  fetch $LEAN_URL "$work/dl/lean.tar.zst" $LEAN_SHA lean.tar.zst; zstd -dc "$work/dl/lean.tar.zst" | tar x -C "$lean" --strip-components=1 || exit 2
  ( cd "$src" && PATH=$lean/bin:$PATH LEAN_NUM_THREADS=$jobs nice lake build @con-leche/con-leche ) > "$ev/con-leche-build.log" 2>&1 || stop "con-leche did not build"
fi
"$bu/bin/ld" --version | head -1 | grep -q ' 2\.41' || stop "binutils is not 2.41"
export PATH=$lean/bin:$PATH; cl=$pk/con-leche/.lake/build/bin/con-leche
[ "$(git -C "$pk/con-leche" rev-parse HEAD)" = $CONLECHE ] || stop "con-leche is at another commit"
[ "$(sum "$cl")" = $CL_SHA ] && step con-leche-identity OK "$CL_SHA" || step con-leche-identity DEVIATION "$(sum "$cl")"
fetch $ARENA_URL "$work/dl/arena.tar.gz" $ARENA_SHA arena.tar.gz; mkdir "$work/arena" && tar xzf "$work/dl/arena.tar.gz" -C "$work/arena" || exit 2
python3 -I -B "$here/corpus/make_corpus.py" "$work/arena" "$pk/con-leche/tests/e2e" "$work/corpus" > "$ev/corpus.log" 2>&1
[ "$(sum "$work/corpus/corpus.json")" = $CORPUS ] && diff -r "$work/corpus" "$here/corpus" -x make_corpus.py > /dev/null && step corpus OK "299 inputs, rebuilt with equal bytes" || step corpus DEVIATION "see corpus.log"

V="python3 -B $here/harness/dopv.py" both="--doppio $bin --con-leche $cl" roots="--root arena=$work/arena --root e2e=$pk/con-leche/tests/e2e" five=$work/five
echo "five rebuilds"; $V rebuild --src "$plain" --tools "$bu/bin" --out "$five" || step rebuild DEVIATION "did not run"
echo "299 inputs, two checkers, one at a time (about 6 minutes)"; $V run $both $roots --out "$five" || step run DEVIATION "did not run"
echo "measurements (about 3 minutes)"; $V measure $both $roots --out "$five" || step measure DEVIATION "did not run"
$V seal --evidence "$five" > "$ev/five-manifest.txt"; $V assess --evidence "$five" --json "$ev/results.json" > "$ev/results.txt"; rc=$?; cat "$ev/results.txt"
python3 - "$ev/results.json" <<'P' && [ $rc = 3 ] && step results OK "as registered for a small host, exit 3" || step results DEVIATION "see results.txt"
import json, sys
r = json.load(open(sys.argv[1])); want = dict(BUILD="PASS", IDENTITY="PASS", PROOF="INCONCLUSIVE", CORRESPONDENCE="INCONCLUSIVE", AGREEMENT="PASS")
sys.exit({c: x["result"] for c, x in r["categories"].items()} != want or any(t["as_registered"] != t["inputs"] for t in r["arena"].values()))
P
$V assess --evidence "$five" --json "$ev/results-again.json" > /dev/null; cmp -s "$ev/results.json" "$ev/results-again.json" && step deterministic OK "two assessments, equal bytes" || step deterministic DEVIATION "assessments differ"
echo "controls of the harness (about 1 minute)"
python3 -B "$here/harness/selftest.py" --evidence "$five" --src "$plain" --tools "$bu/bin" $both $roots --rehearsal "$here/evidence/rehearsal-archive.tar.gz" --out "$work/selftest" > "$ev/selftest.txt" 2>&1; rc=$?
cp "$work"/selftest/{selftest,proof-controls}.jsonl "$ev/" 2> /dev/null; [ $rc = 0 ] && step selftest OK "$(tail -1 "$ev/selftest.txt")" || step selftest DEVIATION "$(tail -1 "$ev/selftest.txt")"
echo "mutation test of the archive reader (about 1 minute)"
python3 -B "$here/harness/proof_controls.py" --evidence "$five" --out "$work/mutation" --mutants > "$ev/mutation.txt" 2>&1; rc=$?; cp "$work/mutation/mutants.jsonl" "$ev/" 2> /dev/null
[ $rc = 0 ] && step mutation OK "$(tail -1 "$ev/mutation.txt")" || step mutation DEVIATION "$(tail -1 "$ev/mutation.txt")"
echo "controls of the corrections (about 7 minutes)"
bash "$src/checker/start-tests/build.sh" "$work/tools" > "$ev/start-tools.log" 2>&1 || stop "the start-test tools did not build"
bash "$here/corrections/apply.sh" "$src" "$work/corrected" > "$ev/apply.log" 2>&1 && step corrections-apply OK "both patches, digests as registered" || step corrections-apply DEVIATION "see apply.log"
python3 -B "$here/corrections/test_corrections.py" --doppio-tree "$src" --corrected "$work/corrected" --tools "$work/tools" --exports "$pk/con-leche/tests/e2e" --packages "$pk" --out "$work/corrections" \
  ${bits:+--bits "$bits"} > "$ev/corrections.txt" 2>&1; rc=$?
cp "$work"/corrections/*.{jsonl,log} "$ev/" 2> /dev/null; t=$(tail -1 "$ev/corrections.txt")
case $rc in 0) step corrections OK "$t" ;; 3) step corrections OK "$t; NOT_RUN ones need another vm.mmap_rnd_bits" ;; *) step corrections DEVIATION "$t" ;; esac
[ "$(sum "$bin")" = $PIN ] && [ -z "$(git -C "$src" status --porcelain --untracked-files=no)" ] && step upstream-unchanged OK "scratch clone" || step upstream-unchanged DEVIATION "scratch clone changed"

mkdir "$ev/five"; cp -r "$five/." "$ev/five/"; date -u +%FT%TZ > "$ev/finished.txt"
( cd "$ev" && find . -type f ! -path ./MANIFEST.sha256 -print0 | LC_ALL=C sort -z | xargs -0 sha256sum > MANIFEST.sha256 )
tar --sort=name --mtime=@0 --owner=0 --group=0 --numeric-owner -C "$work" -cf - evidence | gzip -n > "$work/hc-001-evidence.tar.gz"
echo; [ $bad = 0 ] && echo "hc_accept: AS REGISTERED" || echo "hc_accept: DEVIATION"
echo "PROOF and CORRESPONDENCE are INCONCLUSIVE. 001A is not accepted by this run."
echo "evidence $work/hc-001-evidence.tar.gz"; echo "manifest SHA-256 $(sum "$ev/MANIFEST.sha256") files $(wc -l < "$ev/MANIFEST.sha256")"; echo "archive  SHA-256 $(sum "$work/hc-001-evidence.tar.gz")"
exit $bad
