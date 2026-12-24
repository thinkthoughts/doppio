# RLT-DOP-001A — small-host results

**Date:** 2026-12-24. **Host:** cloud container, Ubuntu 24.04, 2 threads, 7.8 GiB RAM.
**Order:** the addendum, harness and inputs were committed at `16313b09` and pushed before the first run.
**Status:** see [GATE-STATUS.md](GATE-STATUS.md). 001A stays open.

## What was reproduced

| Claim | Result |
|---|---|
| C-01 | The file, `check.conf` and the theorem's text name one digest, `ad803a39…17bfa` |
| C-02 | Five rebuilds with binutils 2.41 are byte-identical to the committed binary. They varied path, user, locale, time zone and umask. A sixth, from a tree without the committed binary, agrees. |
| C-30 | 170 instruction forms, 3,400 random cases: the model agrees with this processor in all. All 20 planted errors were caught. The decoder agreed on 3,483 of 3,500 instructions and refused 17 encodings it leaves out by design; it misread none. |
| C-31 | 7,772 start-test runs pass, after the reruns below |
| C-32 | Arena set: 135 accepted, 95 rejected, 8 declined, as published |
| C-35 | `planted.py`: 119 of 119 |
| C-36 | An empty file returns status 0 |

These results concern identity and behaviour. The soundness theorem itself is still a claim here: Lean has not checked it in this study.

## Frozen controls

Doppio and con-leche, both on sealed inputs. They are related engines, so their agreement is one line of evidence.

| Group | Runs | Outcome |
|---|---:|---|
| Positive P01–P07 | 7 | native 0 from both; study PASS |
| Negative N01–N11 | 11 | native 1 from both; study FAIL |
| Unsupported U01–U05, U07 | 6 | native 2 from both; study UNSUPPORTED |
| Completeness I01–I06 | 6 | as registered, see below |
| Weakened statement I10 | 1 | native 0; study PASS; the statement now says `True` |
| Hard rule "never 0" | 18 | held in all |
| Harness controls | 14 | all held |
| Arena, sealed | 238 | as published |

No record is RLT-RV-admitted. The FAIL rows say that these programs rejected these bytes.

## Findings

**R-1. A native 0 can say very little.** Doppio returned 0 for an empty file, for a header alone, and for an export cut just before its target theorem. The roster rule turned each into INCONCLUSIVE.

**R-2. A misspelt theorem name leads to a native 0.** `leanexport` prints an error, writes only the header and still exits 0. Doppio then accepts the file. Upstream documents this.

**R-3. Path digests miss a swap; sealed inputs catch it.** In V10 a bad file was replaced by a good one for the run and then restored. The path had the same digest before and after, and the naive run returned 0. The sealed run used the bytes it had hashed and returned FAIL. This confirms the reviewer's first condition.

**R-4. A 4096 MiB address-space cap stops Doppio.** V07 returned 125, as predicted from F-05. RLT-RV's present limit would make every Doppio run INCONCLUSIVE.

**R-5. Acceptance and correspondence separate cleanly.** I10 keeps the name `rlt_target` and weakens its statement. Both engines accept it. Only a reading of the statement shows the change.

**R-6. The missing-prelude note is too broad.** The harness lists prelude records absent from a file. Genuine exports omit those they never use, so the note appeared on every accepted control. I06, where a *used* `Bool` record was removed, was still accepted. A useful check compares names used with names declared. It is proposed for 001B.

**R-7. binutils 2.42 gives the same bytes.** Upstream warns that versions other than 2.41 may differ. For this binary, Ubuntu 24.04's version does not.

**R-8. con-leche's executable reproduced locally.** Two builds, in different folders and by different users, have SHA-256 `0ff311da…d61e`.

## Failed and repeated attempts

All logs are in `evidence/attempts/`.

| Component | First attempt | Cause | Then |
|---|---|---|---|
| Start tests, `sizes` and `kinds,entry` | the kernel killed processes for lack of memory | five groups in parallel, some with 2 GB inputs, on 7.8 GiB | one at a time: `sizes` passes |
| Start tests, `/proc/kmsg` | no end after 60 s | run as root, which may read that file; it blocks | as an ordinary user: 319 runs pass |
| `planted.py` | 118 of 119; `kraken-unreadable` wrong | root can read an "unreadable" file | as an ordinary user: 119 of 119 |
| `planted.py`, ordinary user | setup error | the copied packages were unreadable to that user | with its own copy: passes |
| Processor test, 100 cases | stopped twice, at 10 and 23 minutes | about 3 hours projected on 2 threads | 20 cases per form: passes |

Both root effects are properties of our test setup. Upstream's documentation could mention that these two tests need an ordinary user.

## Limits of these results

- One host and one processor model. The VPS run adds a second.
- In control I09 the native status came from a real filtered run, while the "filter present" flag was set by hand. The harness itself refuses a filter only when it inherits one.
- Sealed inputs leave root and same-account debuggers outside the protection.
- The largest arena case used 4.6 GiB of resident memory.

## Seal

`evidence/MANIFEST.sha256` lists every evidence file. Its own SHA-256 is
`b30fa2018407657cccacfd2e54cc73abc42d3e6daf1cdde2474a97a3d51d1ac8`.
