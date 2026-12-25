> **DRAFT, NOT POSTED.** Ready for review. Posting needs Dan's approval.

# planted.py: `Cases.BadUsed` can be compiled by two parallel cases at once

**Commit:** `519cff12133ef034313107a7b46c8822be52f905`. Lean and Lake 4.37.0, Linux x86-64.

Thank you for shipping `planted.py`; it made it easy for us to test `check.sh` independently. We think one of its cases can occasionally fail for a reason unrelated to `check.sh`.

**What happens.** `planted.py` builds shared modules first, so that parallel cases do not compile the same one together. It collects them from the modules that each case names. `Cases.BadUsed` is reached only through imports, from `Cases.AlsoBad` and `Cases.MainBad`, so it is left out. `also-other-definition` and `other-definition` are neighbours in the list and can then compile it at the same moment.

**How we reproduced it.** `race.py` and `race_stagger.py` run the two Lake builds of those cases on a small copy of the files, removing the shared outputs each round. With start offsets of up to 250 ms and some load, 8 of 390 rounds failed:

```
✖ [12/15] Building Cases.BadUsed
error: no such file or directory (error code: 2)
  file: TOP/.lake/build/lib/lean/Cases/BadUsed.olean
```

With `Cases.BadUsed` built beforehand, 0 of 260 rounds failed. Without offsets or load we saw 0 failures in 150. We reproduced the build failure in this reduced project; we have not caught it inside `planted.py` itself.

**A possible fix.** Add `Cases.BadUsed` to the modules built first, beside `Cases.Stale` and `Cases.CThm2`, or follow imports when collecting shared modules.

**Scope.** This affects the test only. We saw nothing wrong with `check.sh`, the binary or the proof.

*Prepared with AI assistance (Claude) and reviewed by [name].*
