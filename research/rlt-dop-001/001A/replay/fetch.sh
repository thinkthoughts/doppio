#!/bin/bash
# fetch.sh HOST REMOTE_WORK LOCAL_DIR [every SECONDS]: copies the sealed archives of replay.sh to this computer and checks each one.
# Runs on macOS or Linux; needs ssh, scp and Python 3.9+. With "every", repeats until the final archive is here and checked. Changes nothing on the host.
set -u
[ $# = 3 ] || { [ $# = 5 ] && [ "$4" = every ]; } || { sed -n 2,3p "$0"; exit 2; }
host=$1 remote=$2 dir=$3 every=${5:-0} here=$(cd "$(dirname "$0")/.." && pwd)
mkdir -p "$dir" || exit 2
once() {
  scp -q "$host:$remote/seals/seals.tsv" "$dir/seals.tsv.new" || { echo "$(date): cannot reach $host, or nothing sealed yet"; return 1; }
  mv "$dir/seals.tsv.new" "$dir/seals.tsv"; bad=0
  while IFS="$(printf '\t')" read -r name a m k; do
    case "$name" in *[!A-Za-z0-9._-]*) echo "unexpected name"; return 1 ;; replay-*.tar.gz) ;; *) echo "unexpected name"; return 1 ;; esac
    [ ! -f "$dir/$name.checked" ] || continue
    scp -q "$host:$remote/seals/$name" "$dir/$name" < /dev/null || { bad=1; continue; }
    if python3 -I -B "$here/reconciliation/verify_archive.py" "$dir/$name" "$a" "$m" "$k" > "$dir/$name.log"; then
      echo "$a" > "$dir/$name.checked"; echo "checked: $name  $a"; else echo "WRONG: $name, see $dir/$name.log"; bad=1; fi
  done < "$dir/seals.tsv"
  return $bad
}
while :; do
  once; rc=$?
  [ "$every" != 0 ] || exit $rc
  last=$(tail -1 "$dir/seals.tsv" 2> /dev/null | cut -f1)
  case "$last" in *-final.tar.gz) [ ! -f "$dir/$last.checked" ] || { echo "final archive is here and checked"; exit 0; } ;; esac
  sleep "$every"
done
