planted.py: two parallel cases can compile `Cases.BadUsed` at the same time

**Commit:** `519cff12133ef034313107a7b46c8822be52f905`. Lean and Lake 4.37.0, Linux x86-64.

Thank you for shipping `planted.py`; it made it easy for us to test `check.sh` independently. One of its cases can occasionally fail for a reason unrelated to `check.sh`. It affects this test only.

**What we saw.** On Ubuntu 22.04, one run ended with 118 of 119 as required. The case `also-other-definition` stopped at step 2, where step 6 is required:

```
✖ [12/15] Building Cases.BadUsed (509ms)
error: no such file or directory (error code: 2)
  file: …/planted/.lake/build/lib/lean/Cases/BadUsed.olean
check: 2 build: lake build Good failed
```

A rerun on the same host gave 119 of 119.

**What we think happens.** `planted.py` builds shared modules first, so that parallel cases do not compile the same one together. It collects them from the modules that each case names. `Cases.BadUsed` is reached only through imports, from `Cases.AlsoBad` and `Cases.MainBad`, so it is left out. The cases `also-other-definition` and `other-definition` are neighbours in the list and can then compile it at the same time.

**How we reproduced it.** Our scripts run the two Lake builds of those cases on a small copy of the files, removing the shared outputs each round:

| `Cases.BadUsed` built beforehand | Start offsets and load | Rounds | Failed |
|---|---|---:|---:|
| no | up to 250 ms, three background Lean processes | 390 | 8 |
| yes | the same | 260 | 0 |
| no | none | 150 | 0 |

We kept the log of one of the 8 failures. It shows the same error on the same file.

**What we have not shown.** The logs of the 118-of-119 run have no times that show the two builds overlapping. The link to that run is an inference from the matching case, module and error.

**A possible fix.** Add `Cases.BadUsed` to the modules built first, beside `Cases.Stale` and `Cases.CThm2`, or follow imports when collecting shared modules.

**Evidence:** [scripts and logs](https://github.com/thinkthoughts/doppio/tree/12387de947de2d93cf1b88efe68a47fe196c98ed/research/rlt-dop-001/001A/reconciliation/evidence-f14), [analysis](https://github.com/thinkthoughts/doppio/blob/12387de947de2d93cf1b88efe68a47fe196c98ed/research/rlt-dop-001/001A/reconciliation/FINDINGS.md).

*Prepared with AI assistance (Claude) and reviewed by Dan Hawkley.*
