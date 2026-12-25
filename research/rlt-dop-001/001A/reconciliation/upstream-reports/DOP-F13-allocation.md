> **DRAFT, NOT POSTED.** Held until the VPS value of `vm.mmap_rnd_bits` is read, and then for Dan's review.

# start-tests: `cmdline` can fail at `--work-gib` 60000 and 63000 with 32-bit mmap randomisation

**Commit:** `519cff12133ef034313107a7b46c8822be52f905`. Binary `ad803a392c206e5ace44983dac0fac5e2b6b59371b280e47b41e69c58fa17bfa`.

**What we saw.** On Ubuntu 22.04 (Linux 6.8, 15 GiB RAM), the `cmdline` group with seed 1 failed 1 of 6,299 runs, then 3 on a rerun. All were `--work-gib` 60000 or 63000: status 125, where the test wants 0 or 3. The second `mmap` returned `ENOMEM`:

```
mmap(NULL, 67645734912000, …, MAP_PRIVATE|MAP_ANONYMOUS|MAP_NORESERVE, -1, 0) = 0x3817f8000000
mmap(NULL, 67645737009152, …, MAP_PRIVATE|MAP_ANONYMOUS|MAP_NORESERVE, -1, 0) = -1 ENOMEM
```

**Why, we think.** The first region left 56.1 TiB below it and 10.4 TiB above it, and the second needs 61.5 TiB. `g_cmdline` allows for random placement within 3 TiB of 2^47. That covers `vm.mmap_rnd_bits=28`, which moves mappings by up to 1 TiB. At 32 they move by up to 16 TiB. The VPS was set to [value to be read].

**How to reproduce.** On a throwaway machine, set `vm.mmap_rnd_bits=32` and run the `cmdline` group. On our second host (Linux 6.18) it passed 2 of 2 times at 28 and failed 6 of 6 times at 32. Nothing else was changed.

**A possible fix.** Widen the band in which any status is accepted from `3 << 40` to a little over 16 TiB, or read `vm.mmap_rnd_bits`.

**Scope.** This affects the test only, at sizes thousands of times the default. Doppio answered 125, as documented.

*Prepared with AI assistance (Claude) and reviewed by [name].*
