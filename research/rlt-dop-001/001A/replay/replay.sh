#!/bin/bash
# replay.sh: RLT-DOP-001A3, larger-host acceptance: gates A4, A5, A6d (100 cases per form) and A6f. See RUNBOOK.md.
#
#   replay.sh --work DIR --preflight           check the host and stop
#   replay.sh --work DIR                       first start; DIR is a folder that does not exist yet
#   replay.sh --work DIR --resume [--fresh]    go on after an interruption; --fresh builds again from nothing
#   replay.sh --work DIR --status              what is done, and the digests of the sealed archives
#
#   --hours H     stop this many hours after the first start (default 10.5)
#   --threads N   Lean files compiled at once (default: hardware threads, at most 32)
#   --workers N   con-leche workers (default 8)
#   --rehearsal TREE   test of this script itself on a small stand-in tree: every result is marked REHEARSAL
#
# Ordinary user, Linux x86-64. Each finished stage is sealed into DIR/seals/ at once, so evidence survives a later failure.
# It deletes nothing: what a new attempt replaces is moved to DIR/aside/.
# Exit 0: A4, A5, A6d, A6f all PASS. 1: a gate deviates. 2: the host or a download is not as required.
# 3: unfinished, or a gate that needs the reviewer (INCONCLUSIVE, RESUMED, NOT_RUN).
set -uo pipefail
umask 022
DOPPIO=519cff12133ef034313107a7b46c8822be52f905
PIN=ad803a392c206e5ace44983dac0fac5e2b6b59371b280e47b41e69c58fa17bfa
LEAN_URL=https://releases.lean-lang.org/lean4/v4.37.0/lean-4.37.0-linux.tar.zst
LEAN_SHA=7b808df6098591a7f3ce1d473e7a6d55043683fc9fb35242db744ce871f25a43
BU_URL=https://ftp.gnu.org/gnu/binutils/binutils-2.41.tar.xz
BU_SHA=ae9a5789e23459e59606e6714723f2d3ffc31c03174191ef0d015bdf06007450
AXIOMS='axioms Classical.choice Quot.sound propext;'
GATES="A4 A5 A6d A6f"
SILENT=${RLT_SILENT:-5400}              # con-leche silent this long (seconds) counts as hanging; upstream measured 13 minutes
here=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd); repo=$(git -C "$here" rev-parse --show-toplevel) || exit 2
work= mode=start fresh=0 hours=10.5 workers=8 tree= threads=$(nproc); [ "$threads" -le 32 ] || threads=32
while [ $# -gt 0 ]; do
  case "$1" in
    --work) work=$2; shift 2 ;; --hours) hours=$2; shift 2 ;; --threads) threads=$2; shift 2 ;; --workers) workers=$2; shift 2 ;;
    --rehearsal) tree=$(realpath "$2"); shift 2 ;; --preflight) mode=preflight; shift ;; --resume) mode=resume; shift ;;
    --status) mode=status; shift ;; --fresh) fresh=1; shift ;; *) sed -n 2,20p "$0"; exit 2 ;;
  esac
done
stop() { echo "stop: $*"; exit 2; }
sum() { sha256sum "$1" | cut -d' ' -f1; }
[ -n "$work" ] || stop "--work is needed"
work=$(realpath -m "$work"); st=$work/state

show() { for g in $GATES A4-doppio-self-check UPSTREAM; do printf '%-22s %s\n' "$g" "$(cat "$st/gate-$g" 2> /dev/null || echo 'NOT_RUN')"; done
  echo "sealed archives (name, archive SHA-256, manifest SHA-256, files):"; cat "$work/seals/seals.tsv" 2> /dev/null; }
if [ $mode = status ]; then [ -d "$st" ] || stop "$work holds no run"; show; exit 0; fi

# ---------------------------------------------------------------- preflight
[ "$(id -u)" != 0 ] || stop "run this as an ordinary user"
[ "$(uname -sm)" = "Linux x86_64" ] || stop "needs Linux on x86-64"
miss=(); for t in git curl python3 gcc g++ make tar xz zstd gzip flock timeout awk find sha256sum setsid llvm-objdump; do command -v $t > /dev/null || miss+=("$t"); done
[ ${#miss[@]} = 0 ] || stop "missing: ${miss[*]}"
python3 -c 'import sys; sys.exit(sys.version_info < (3, 12))' || stop "needs Python 3.12 or later (A6d)"
par=$work; while [ ! -d "$par" ]; do par=$(dirname "$par"); done
[ -w "$par" ] || stop "$par is not writable"
mem=$(awk '/MemAvailable/ {print int($2 / 1048576)}' /proc/meminfo); free=$(df -Pk "$par" | awk 'NR == 2 {print int($4 / 1048576)}')
echo "host: $(. /etc/os-release; echo "$PRETTY_NAME"), Linux $(uname -r), $(nproc) threads, $mem GiB memory available, $free GiB disk free"
hostrec=${RLT_HOST_RECORD:-$HOME/rlt-host-settings.txt}     # written by root during setup: ordinary users cannot read vm.mmap_rnd_bits
[ -s "$hostrec" ] || [ -n "$tree" ] || stop "$hostrec is missing; the runbook's setup step writes it"
echo "settings: overcommit_memory $(cat /proc/sys/vm/overcommit_memory), build threads $threads, con-leche workers $workers"
if [ -z "$tree" ]; then
  [ "$(nproc)" -ge 16 ] || stop "needs 16 hardware threads"
  [ "$mem" -ge 88 ] || stop "needs 88 GiB of available memory"
  need=140; [ $mode != resume ] || { need=60; [ $fresh = 0 ] || need=100; }
  [ "$free" -ge $need ] || stop "needs $need GiB free"
fi
[ "$(cat /proc/sys/vm/overcommit_memory)" != 2 ] || stop "vm.overcommit_memory is 2; Doppio reserves about 42 GiB of address space"
[ "$(cat /proc/sys/vm/memfd_noexec 2> /dev/null || echo 0)" -lt 2 ] || stop "vm.memfd_noexec forbids sealed programs"
[ "$(ulimit -v)" = unlimited ] || stop "ulimit -v is set"
git -C "$repo" cat-file -e "$DOPPIO^{commit}" 2> /dev/null || stop "commit $DOPPIO is not in this clone; clone without --depth"
[ -z "$(git -C "$repo" status --porcelain -- "$here")" ] || [ -n "$tree" ] || stop "the files of $here differ from the commit"
if [ $mode != resume ]; then
  [ ! -e "$work" ] || stop "$work exists; use --resume, or another folder"
  for u in $LEAN_URL $BU_URL; do curl -fsSIL --max-time 30 -o /dev/null "$u" || stop "cannot reach $u"; done
  for u in https://github.com/leanprover/con-leche https://github.com/AeneasVerif/kraken; do
    timeout 60 git ls-remote "$u" HEAD > /dev/null || stop "cannot reach $u"; done
fi
echo "preflight: ok"; [ $mode != preflight ] || exit 0

# ---------------------------------------------------------------- folders, lock, attempt
if [ $mode = resume ]; then [ -d "$st" ] || stop "$work holds no run"; else mkdir -p "$work"/{state,seals,dl,tmp,evidence,aside} || exit 2; date +%s > "$st/start"; fi
[ "$(cat "$st/tree" 2> /dev/null)" = "$tree" ] || [ $mode != resume ] || stop "this run was started with other --rehearsal"; echo "$tree" > "$st/tree"
exec 9> "$work/lock"; flock -n 9 || stop "another run, or a process left by one, still uses $work: $(for p in /proc/[0-9]*; do ls -l "$p/fd" 2> /dev/null | grep -q " $work/lock$" && q=${p#/proc/} && [ "$q" != $$ ] && [ "$(ps -o pgid= -p "$q" | tr -d ' ')" != "$(ps -o pgid= -p $$ | tr -d ' ')" ] && ps -o pid=,args= -p "$q"; done | cut -c1-100). Wait for it, or stop it"
n=$(( $(cat "$st/attempt" 2> /dev/null || echo 0) + 1 )); echo $n > "$st/attempt"
ev=$work/evidence/attempt-$n; mkdir "$ev" "$work/aside/$n" || exit 2
src=$work/doppio child= mon=
export TMPDIR=$work/tmp PYTHONDONTWRITEBYTECODE=1 GIT_CONFIG_GLOBAL=$work/gitconfig; unset ELAN_TOOLCHAIN LEAN_PATH LEAN_SRC_PATH
git config --global advice.detachedHead false; git config --global user.name rlt; git config --global user.email rlt@localhost
export PATH=$work/lean/bin:$PATH
end=$(( $(cat "$st/start") + $(awk "BEGIN {print int($hours * 3600)}") ))
left() { echo $(( end - $(date +%s) )); }
say() { echo "$(date -u +%FT%TZ) $*" | tee -a "$ev/run.log" || true; }
is_done() { [ -e "$st/$1.done" ]; }
aside() { local f; for f in "$@"; do [ ! -e "$f" ] || mv "$f" "$work/aside/$n/" || exit 2; done; }
gate() { local s=$2; [ -z "$tree" ] || s=REHEARSAL-$2; printf '%s\t%s\t%s\tattempt %s\n' "$1" "$s" "$3" $n >> "$work/evidence/gates.tsv"; echo "$s: $3" > "$st/gate-$1"; say "gate $1 $s: $3"; }

# seal NAME: a snapshot of all evidence so far, with its manifest, in a new archive
seal() {
  local k snap name; k=$(printf %02d $(( $(ls "$work/seals" | grep -c 'gz$') + 1 ))); name=replay-$k-$1.tar.gz
  snap=$(mktemp -d "$work/tmp/seal.XXXXXX") && cp -a "$work/evidence" "$snap/evidence" || { say "no snapshot for $name"; return 1; }
  ( cd "$snap/evidence" && find . -type f ! -name MANIFEST.sha256 -print0 | LC_ALL=C sort -z | xargs -0 sha256sum > MANIFEST.sha256 )
  tar --sort=name --mtime=@0 --owner=0 --group=0 --numeric-owner -C "$snap" -cf - evidence | gzip -n > "$snap/$name" && mv "$snap/$name" "$work/seals/$name" || { say "sealing $name failed"; return 1; }
  printf '%s\t%s\t%s\t%s\n' "$name" "$(sum "$work/seals/$name")" "$(sum "$snap/evidence/MANIFEST.sha256")" "$(wc -l < "$snap/evidence/MANIFEST.sha256")" >> "$work/seals/seals.tsv"
  echo "sealed: $(tail -1 "$work/seals/seals.tsv")"
}
finish() {   # finish REASON
  trap - EXIT; trap '' INT TERM HUP
  [ -z "$mon" ] || kill "$mon" 2> /dev/null
  [ ! -s "$ev/usage.txt" ] || awk 'NR == 1 {m = $2; d = $3} {if ($2 < m) m = $2; if ($3 < d) d = $3} END {printf "lowest memory available %.1f GiB; lowest disk free %.1f GiB\n", m / 1048576, d / 1048576}' "$ev/usage.txt" > "$ev/peaks.txt"
  say "end of attempt $n: $1"; seal "$1"; echo; show
  local rc=0 g s
  for g in $GATES; do s=$(cat "$st/gate-$g" 2> /dev/null || echo NOT_RUN); s=${s#REHEARSAL-}
    case "$s" in PASS*) ;; DEVIATION*) rc=1; break ;; *) rc=3 ;; esac; done
  grep -q PASS "$st/gate-UPSTREAM" 2> /dev/null || [ $rc != 0 ] || rc=3
  [ "$1" != error ] || rc=2
  echo "001A is not accepted by this run. The reviewer decides."; exit $rc
}
interrupted() { say "signal received"; [ -z "$child" ] || { kill -TERM "$child" 2> /dev/null; wait "$child" 2> /dev/null; }; finish interrupted; }
trap interrupted INT TERM; trap '' HUP; trap 'finish error' EXIT

# run SECONDS LOG COMMAND...: with a time limit, in its own process group; 124 or 137 when the limit ended it
run() { local s=$1 log=$2 rc l; shift 2; l=$(left); [ "$s" -le "$l" ] || s=$l; [ "$s" -gt 0 ] || return 124
  timeout -k 60 "$s" "$@" > "$log" 2>&1 & child=$!; wait $child; rc=$?; child=; return $rc; }
time_for() { [ "$(left)" -gt "$1" ] && return 0; say "$2: $(left) s left of the window, too little to start"; return 1; }
fetch() { [ -f "$2" ] && [ "$(sum "$2")" = "$3" ] && return 0; curl -fsSL --retry 3 -o "$2" "$1" || { say "cannot download $1"; exit 2; }
  [ "$(sum "$2")" = "$3" ] || { say "$2 has another SHA-256 than registered"; exit 2; }; }

{ date -u +%FT%TZ; echo "harness commit $(git -C "$repo" rev-parse HEAD)"; echo "script $(sum "$0")"; echo "mode $mode fresh=$fresh threads=$threads workers=$workers hours=$hours rehearsal=${tree:-no}"
  echo "boot $(cat /proc/sys/kernel/random/boot_id)"; uname -srvm; grep PRETTY /etc/os-release; lscpu; free -m; df -h "$work" | tail -1; python3 --version; gcc --version | head -1; llvm-objdump --version | grep version
  grep . /proc/sys/vm/{overcommit_memory,max_map_count} /proc/sys/kernel/randomize_va_space; echo "written by root during setup:"; cat "$hostrec"; } > "$ev/environment.txt" 2>&1
( while kill -0 $$ 2> /dev/null; do echo "$(date +%s) $(awk '/MemAvailable/ {print $2}' /proc/meminfo) $(df -Pk "$work" | awk 'NR == 2 {print $4}')"; sleep 10; done ) > "$ev/usage.txt" 9>&- & mon=$!
say "attempt $n, $(left) s left of the window"

# ---------------------------------------------------------------- setup
clone() { if [ -n "$tree" ]; then cp -a "$tree" "$src"; else git clone -q --no-checkout "$repo" "$src" && git -C "$src" checkout -q --detach $DOPPIO; fi || { say "no scratch clone"; exit 2; }; }
if ! is_done setup; then
  aside "$work/lean" "$work/bu" "$work/binutils" "$src"
  if [ -z "$tree" ]; then
    fetch $LEAN_URL "$work/dl/lean.tar.zst" $LEAN_SHA; fetch $BU_URL "$work/dl/binutils.tar.xz" $BU_SHA
    mkdir -p "$work/lean" "$work/bu/build"
    zstd -dc "$work/dl/lean.tar.zst" | tar x -C "$work/lean" --strip-components=1 && tar xf "$work/dl/binutils.tar.xz" -C "$work/bu" || { say "unpacking failed"; exit 2; }
    ( cd "$work/lean/bin" && sha256sum lean lake leanexport leanchecker ) > "$ev/lean-tools.sha256"
    run 3600 "$ev/binutils-build.log" bash -c 'cd "$1/bu/build" && ../binutils-2.41/configure --prefix="$1/binutils" --target=x86_64-linux-gnu --program-prefix= --disable-nls --disable-gdb \
      --disable-gprofng --disable-werror --disable-plugins --disable-gold && make -j"$2" MAKEINFO=true && make install MAKEINFO=true' _ "$work" "$threads" || { say "binutils did not build"; exit 2; }
  fi
  clone; touch "$st/setup.done"
elif [ $fresh = 1 ]; then
  aside "$src" "$st"/check.done "$st"/inventory.done "$st"/bytes.done "$st"/forms.done "$st"/selfcheck.done "$st"/check.result "$st"/gate-*; clone
fi
bin=$src/checker/bin/doppio
[ "$(sum "$bin")" = $PIN ] || { gate UPSTREAM DEVIATION "the binary is not the pinned one"; exit 2; }
# before hours of building: does this host grant Doppio its default reservation?
python3 -B "$here/replay/replay_check.py" doppio "$bin" "$here/inputs/rlt_target.ndjson" "$ev/allocation-check.json" 120 rlt_target > "$ev/allocation-check.log" 2>&1 \
  || { say "Doppio did not accept the small file, see allocation-check.log (DOP-F13)"; exit 2; }
seal setup

# ---------------------------------------------------------------- A4 and A5: upstream's check.sh with the Lean kernel
if ! is_done check && time_for 1800 check; then
  w=$workers
  for try in 1 2; do
    out=$work/check-$n-$try log=$ev/check-$try.log inc=; [ -z "$(find "$src" -name .lake -prune -print -quit)" ] || inc=--incremental
    say "check.sh try $try: workers $w ${inc:-from nothing}"; t0=$(date +%s); why=; : > "$log"
    ( cd "$src" && exec env LEAN_NUM_THREADS="$threads" timeout -k 60 "$(left)" ./check.sh $inc --jobs="$w" --lean-kernel --out="$out" ) >> "$log" 2>&1 & child=$!
    while kill -0 $child 2> /dev/null; do
      sleep 5 9>&- & wait $!
      case "$(grep '^check: [0-9]' "$log" | tail -1)" in "check: 5"*)
        [ $(( $(date +%s) - $(stat -c %Y "$log") )) -lt $SILENT ] || { why=silent; say "con-leche silent for $SILENT s: stopped"; kill -TERM $child; break; } ;; esac
    done
    wait $child; rc=$?; child=; [ -n "$why" ] || { [ $rc != 124 ] && [ $rc != 137 ]; } || why=time
    echo "try $try exit $rc ${why:-ended by itself} after $(( $(date +%s) - t0 )) s" | tee -a "$ev/check.exit"
    mkdir -p "$ev/check-$try"; find "$out" -maxdepth 1 -type f -size -20M -exec cp {} "$ev/check-$try/" \; 2> /dev/null
    grep -A1 '^check: 3 statement' "$log" > "$ev/statement-as-read-$try.txt"
    [ "$why" = silent ] && [ $try = 1 ] && [ "$w" != 1 ] && time_for 7200 "one more try with one worker" || break
    w=1; SILENT=$((SILENT * 3))          # upstream's own advice for this case: --incremental --jobs=1
  done
  last=$(tail -1 "$log"); echo "$out/headline.ndjson" > "$st/export"
  case "$rc:$last" in
    "0:CHECKED: Doppio.sound, and the additional theorem Doppio.safe (built from nothing; $AXIOMS"*) echo "PASS CHECKED from nothing" ;;
    "0:CHECKED: Doppio.sound, and the additional theorem Doppio.safe (built from compiled files that were here; $AXIOMS"*) echo "RESUMED CHECKED, on compiled files of an earlier attempt or try" ;;
    3:*) echo "INCONCLUSIVE a second checker gave no verdict" ;; 1:*) echo "DEVIATION $last" ;;
    *) if [ -n "$why" ]; then echo "NOT_RUN stopped: $why"; else echo "DEVIATION exit $rc: $last"; fi ;;
  esac > "$st/check.result"
  read -r r text < "$st/check.result"
  if grep -q '^check: 8 Lean kernel on the export: exit 0' "$log"; then gate A5 PASS "leanchecker accepts the export"
  elif grep -q '^check: 8 Lean kernel on the export: exit 1' "$log"; then gate A5 DEVIATION "leanchecker rejects the export"; else gate A5 NOT_RUN "see check-$try.log"; fi
  case $r in PASS|RESUMED|DEVIATION) touch "$st/check.done" ;; esac
  [ $r = PASS ] || [ $r = RESUMED ] || gate A4 $r "$text"
  seal check
fi

# ---------------------------------------------------------------- our own reading of the export completes A4
if is_done check && ! is_done inventory && read -r r text < "$st/check.result" && [ $r != DEVIATION ] && time_for 600 inventory; then
  run 7200 "$ev/inventory.log" python3 -B "$here/replay/replay_check.py" inventory "$(cat "$st/export")" "$ev/export-inventory.json" Doppio.sound Doppio.safe; rc=$?
  case $rc in 0) gate A4 $r "$text; three axioms and both theorems in the export by our own parser. Statement to compare with C-10"; touch "$st/inventory.done" ;;
    124|137) gate A4 NOT_RUN "inventory ran out of time" ;; *) gate A4 DEVIATION "see inventory.log"; touch "$st/inventory.done" ;; esac
  seal inventory
fi
# ---------------------------------------------------------------- A6f
if is_done check && ! is_done bytes && time_for 900 A6f; then
  run 7200 "$ev/A6f-bytes-layer.log" bash -c 'cd "$1" && bash checker/bytes-layer.sh --check' _ "$src"; rc=$?
  if [ $rc = 0 ] && [ "$(tail -1 "$ev/A6f-bytes-layer.log")" = "bytes-layer: PASS" ]; then gate A6f PASS "generated byte layer reproduced"; touch "$st/bytes.done"
  elif [ $rc = 124 ] || [ $rc = 137 ]; then gate A6f NOT_RUN "time limit"; else gate A6f DEVIATION "exit $rc, see A6f-bytes-layer.log"; touch "$st/bytes.done"; fi
  seal A6f
fi
# ---------------------------------------------------------------- A6d, upstream's default size
if is_done check && ! is_done forms && time_for 1800 A6d; then
  run 14400 "$ev/A6d-forms.log" bash -c 'cd "$1/doppio" && PATH=$1/binutils/bin:$PATH JOBS=$2 bash checker/forms/test.sh 100 1 "$1/forms-$3"' _ "$work" "$threads" $n; rc=$?
  cp "$work/forms-$n"/{processor.tsv,decoder.txt,FORMS.tsv} "$ev/" 2> /dev/null; f=$ev/A6d-forms.log
  if [ $rc = 0 ] && [ "$(tail -1 "$f")" = "forms: PASS" ] && grep -q '^170 forms, 17000 cases: 17000 agree, 0 differ, 0 did not run' "$f" && grep -q '^controls: 100 of 100 ' "$f"; then
    gate A6d PASS "100 cases per form, 17000 agree, 100 of 100 planted differences reported"; touch "$st/forms.done"
  elif [ $rc = 124 ] || [ $rc = 137 ]; then gate A6d NOT_RUN "time limit"; else gate A6d DEVIATION "exit $rc, see A6d-forms.log"; touch "$st/forms.done"; fi
  seal A6d
fi
# ---------------------------------------------------------------- Doppio on its own proof, sealed input: corroboration only
if is_done inventory && [ "$(cut -d' ' -f1 "$st/check.result")" != DEVIATION ] && ! is_done selfcheck && time_for 1200 "Doppio self-check"; then
  run 9000 "$ev/doppio-sealed.log" python3 -B "$here/replay/replay_check.py" doppio "$bin" "$(cat "$st/export")" "$ev/doppio-sealed.json" 7200 Doppio.sound Doppio.safe; rc=$?
  case $rc in 0) gate A4-doppio-self-check PASS "study PASS, corroboration only: the theorem under test"; touch "$st/selfcheck.done" ;; 124|137) gate A4-doppio-self-check NOT_RUN "time limit" ;;
    *) gate A4-doppio-self-check DEVIATION "see doppio-sealed.log"; touch "$st/selfcheck.done" ;; esac
fi
if [ "$(sum "$bin")" = $PIN ] && { [ -n "$tree" ] || { [ "$(git -C "$src" rev-parse HEAD)" = $DOPPIO ] && [ -z "$(git -C "$src" status --porcelain --untracked-files=no)" ]; }; }; then
  gate UPSTREAM PASS "scratch clone unchanged"; else gate UPSTREAM DEVIATION "the scratch clone changed"; fi
is_done check && { is_done inventory || grep -q ^DEVIATION "$st/check.result"; } && is_done bytes && is_done forms && finish final || finish unfinished
