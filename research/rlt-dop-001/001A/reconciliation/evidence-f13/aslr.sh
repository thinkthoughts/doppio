#!/bin/bash
# aslr.sh <doppio> <small export> <runs>: counts refusals per --work-gib size at vm.mmap_rnd_bits 28 and 32. Root, on a throwaway machine.
# The setting found at the start is put back at the end.
set -u; exe=$1 f=$2 n=$3 k=/proc/sys/vm/mmap_rnd_bits; old=$(cat $k); trap 'echo $old > $k; echo "restored mmap_rnd_bits $(cat $k)"' EXIT
echo "$(uname -r); mmap_rnd_bits at start $old; randomize_va_space $(cat /proc/sys/kernel/randomize_va_space); overcommit $(cat /proc/sys/vm/overcommit_memory)"
sha256sum "$exe" "$f" | cut -c1-64
for b in 28 32; do echo $b > $k || exit 2
  for g in 40000 60000 63000; do ok=0 no=0 other=0
    for ((i=0;i<n;i++)); do "$exe" "$f" --work-gib $g > /dev/null 2>&1; case $? in 0) ok=$((ok+1));; 125) no=$((no+1));; *) other=$((other+1));; esac; done
    echo "bits=$(cat $k) work-gib=$g runs=$n status0=$ok status125=$no other=$other"; done; done
