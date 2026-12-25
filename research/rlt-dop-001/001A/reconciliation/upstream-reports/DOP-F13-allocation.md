start-tests: `cmdline` fails at `--work-gib` 60000 and 63000 when `vm.mmap_rnd_bits` is 32

**Commit:** `519cff12133ef034313107a7b46c8822be52f905`. Binary SHA-256 `ad803a392c206e5ace44983dac0fac5e2b6b59371b280e47b41e69c58fa17bfa`.

Thank you for shipping the start tests with Doppio. One group can fail on hosts with 32-bit mmap randomisation. It affects the test only: Doppio answered 125, as documented.

**What we saw.** On Ubuntu 22.04 (Linux 6.8.0-138, x86-64, 15 GiB RAM), `run.py --groups cmdline --seed 1` failed 1 of 6,299 runs, then 3 on a rerun. All failures were at `--work-gib` 60000 or 63000, with status 125 where the test wants 0 or 3. A trace at 63000 shows the second mapping refused:

```
mmap(NULL, 67645734912000, PROT_READ|PROT_WRITE, MAP_PRIVATE|MAP_ANONYMOUS|MAP_NORESERVE, -1, 0) = 0x3817f8000000
mmap(NULL, 67645737009152, PROT_READ|PROT_WRITE, MAP_PRIVATE|MAP_ANONYMOUS|MAP_NORESERVE, -1, 0) = -1 ENOMEM (Cannot allocate memory)
```

**Why.** The first mapping leaves 56.1 TiB below it and 10.4 TiB above it, and the second needs 61.5 TiB. In `g_cmdline`, any status is accepted only when less than 3 TiB would be spare:

```python
if 2 * (n << 30) > big - (3 << 40):
```

That covers `vm.mmap_rnd_bits=28`, which moves mappings by up to 1 TiB. At 32 they move by up to 16 TiB. We read the setting on that host after the runs, and it was 32.

**How to reproduce.** On a throwaway machine, set `vm.mmap_rnd_bits=32` and run the `cmdline` group. On a second host (Linux 6.18), changing only this setting:

| | 28 | 32 |
|---|---|---|
| `cmdline` group, seed 1 | 2 of 2 passed | 6 of 6 failed, 2 or 3 failures each |
| `--work-gib 60000`, refused | 0 of 400 | 142 of 400 |
| `--work-gib 63000`, refused | 0 of 400 | 284 of 400 |
| `--work-gib 40000`, refused | 0 of 400 | 0 of 400 |

**A possible fix.** Widen the band from `3 << 40` to a little over 16 TiB, or derive it from `vm.mmap_rnd_bits` (ordinary users may be unable to read it).

**Evidence:** [scripts and logs](https://github.com/thinkthoughts/doppio/tree/12387de947de2d93cf1b88efe68a47fe196c98ed/research/rlt-dop-001/001A/reconciliation/evidence-f13), [analysis](https://github.com/thinkthoughts/doppio/blob/12387de947de2d93cf1b88efe68a47fe196c98ed/research/rlt-dop-001/001A/reconciliation/FINDINGS.md), [the setting on the first host](https://github.com/thinkthoughts/doppio/blob/12387de947de2d93cf1b88efe68a47fe196c98ed/research/rlt-dop-001/001A/addenda/VPS-CONFIG-001/ADDENDUM.md).

*Prepared with AI assistance (Claude) and reviewed by Dan Hawkley.*
