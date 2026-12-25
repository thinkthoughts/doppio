> **DRAFT, NOT POSTED.** For Dan's review. Checked 2026-12-24: the upstream tracker holds one merged pull request and no report of this.

# planted.py: `Cases.BadUsed` can be compiled by two parallel cases at once

**Commit:** `519cff12133ef034313107a7b46c8822be52f905`. Lean and Lake 4.37.0, Linux x86-64.

Thank you for shipping `planted.py`; it made it easy for us to test `check.sh` independently. We think one of its cases can occasionally fail for a reason unrelated to `check.sh`.

**What we saw.** On an Ubuntu 22.04 host, one run ended with 118 of 119 as required. The case `also-other-definition` stopped at step 2 instead of step 6:

```
✖ [12/15] Building Cases.BadUsed (509ms)
error: no such file or directory (error code: 2)
  file: …/planted/.lake/build/lib/lean/Cases/BadUsed.olean
check: 2 build: lake build Good failed
```

A rerun on the same host gave 119 of 119.

**What we think happens.** `planted.py` builds shared modules first, so that parallel cases do not compile the same one together. It collects them from the modules that each case names. `Cases.BadUsed` is reached only through imports, from `Cases.AlsoBad` and `Cases.MainBad`, so it is left out. `also-other-definition` and `other-definition` are neighbours in the list and can then compile it at the same moment.

**How we reproduced it.** Our scripts run the two Lake builds of those cases on a small copy of the files, removing the shared outputs each round. With start offsets of up to 250 ms and some load, 8 of 390 rounds failed with the same error. With `Cases.BadUsed` built beforehand, 0 of 260 failed. Without offsets or load we saw 0 failures in 150.

Our logs from the original run do not show the two builds overlapping, so the link to that run is an inference from the matching case, module and error.

Scripts and logs: https://github.com/thinkthoughts/doppio/tree/rlt-dop-001a/research/rlt-dop-001/001A/reconciliation/evidence-f14

**A possible fix.** Add `Cases.BadUsed` to the modules built first, beside `Cases.Stale` and `Cases.CThm2`, or follow imports when collecting shared modules.

**Scope.** This affects the test only. We saw nothing wrong with `check.sh`, the binary or the proof.

*Prepared with AI assistance (Claude) and reviewed by [name].*
