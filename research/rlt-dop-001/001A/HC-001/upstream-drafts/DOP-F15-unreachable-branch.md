start-tests: the strict check at `--work-gib 65536` in `cmdline` is unreachable

**Commit:** `519cff12133ef034313107a7b46c8822be52f905`. Binary SHA-256 `ad803a392c206e5ace44983dac0fac5e2b6b59371b280e47b41e69c58fa17bfa`.

This is a small gap in one test, in the same condition as #2. Doppio itself behaves as documented: at 65536 it answers 125 with "cannot map memory", every time we ran it.

**Where.** `g_cmdline` in `checker/start-tests/run.py`, lines 580–584:

```python
if 2 * (n << 30) > big - (3 << 40):
    # two regions of n GiB: whether they fit depends on the random places of what is mapped
    traced("cmdline", case, args_, want={0, 3, 1, 125}, want_path=name, judge=False, opts=quick)
elif 2 * (n << 30) >= big:
    traced("cmdline", case, args_, want=125, want_err=E["no_map"], want_path=name)
```

**Why.** Every size that satisfies the second condition also satisfies the first, so the `elif` never runs. The one size it is meant for is 65536, the largest that the command line takes: two regions of 64 TiB fill the whole 2^47-byte address space, and a refusal is certain. That size now goes to the lenient branch, which allows four statuses, leaves the message unread and skips the comparison with a regular file.

**How we checked.**

1. We replaced the body of the `elif` with an exit. The group still passed, 6,299 of 6,299, with seeds 1, 2 and 3.
2. We built four copies of Doppio that are wrong only when a mapping is refused at 65536, and ran the group with seed 1:

| At 65536 the copy | Group as it is | With the conditions swapped |
|---|---|---|
| prints `verdict 0`, exits 0 | PASS | FAILED |
| prints `verdict 1`, exits 1 | PASS | FAILED |
| prints `verdict 3`, exits 3 | PASS | FAILED |
| exits 125 with the message for a bad number | PASS | FAILED |
| *the binary of this repository* | PASS | PASS |

The first copy also accepts a file that Doppio rejects. An exit 0 that prints no verdict line is caught today, by the general check in `traced`.

**A possible fix.** Test the stricter condition first:

```python
if 2 * (n << 30) >= big:
    traced("cmdline", case, args_, want=125, want_err=E["no_map"], want_path=name)
elif 2 * (n << 30) > big - (3 << 40):
    # two regions of n GiB: whether they fit depends on the random places of what is mapped
    traced("cmdline", case, args_, want={0, 3, 1, 125}, want_path=name, judge=False, opts=quick)
```

The band's width is the separate question of #2. Both changes fit together.

**Scope.** This concerns test coverage at one size. The theorem allows `mmap` to fail, and `check.sh` is unaffected.

**Evidence:** [scripts and results](https://github.com/thinkthoughts/doppio/tree/7fb459f13b6f44e9f2d1c9c1efa3c563004169d8/research/rlt-dop-001/001A/HC-001/f15-evidence).

*Prepared with AI assistance (Claude) and reviewed by Dan Hawkley.*
