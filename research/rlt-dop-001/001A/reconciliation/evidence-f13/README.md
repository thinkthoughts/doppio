# Runs behind DOP-F13

Developer host: Linux 6.18, x86-64, 7.8 GiB RAM. 2026-12-24. Binary `ad803a39…17bfa`; small export `38086651…e8ada`, the file `00002-g` from the diagnostic archive.

| File | Content |
|---|---|
| `aslr.sh`, `aslr.log` | 400 runs per size at `vm.mmap_rnd_bits` 28 and 32 |
| `layout.py`, `layout.log` | 600 traced runs: is each refusal predicted by the free space left? |
| `cmdline-groups.log` | upstream's unmodified `cmdline` group, seed 1: twice at 28, six times at 32 |

Only `vm.mmap_rnd_bits` changed between the halves. The host's own value, 28, was put back afterwards.
