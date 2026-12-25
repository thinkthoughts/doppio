# Findings DOP-F13 and DOP-F14

`DOP-F13` and `F-13` name the same finding, as do `DOP-F14` and `F-14`. The versions at `558df4b7` were written before the VPS archives arrived.

## DOP-F13 — The start tests expect very large reservations to succeed

| | |
|---|---|
| **State** | **Explained.** `ENOMEM` confirmed in the archives, mechanism reproduced on the developer host, VPS setting read as 32 afterwards |
| **Gate** | A6c stays a **deviation**, accepted by [exception RX-001](../REVIEWER-DECISIONS-001.md) |
| **Soundness** | No violation. Every refused run ended with 125, "nothing checked". |
| **Upstream report** | [Approved](upstream-reports/ISSUES.md) |

**On the VPS**

| Source | `--work-gib` 40000 | 60000 | 63000 |
|---|---|---|---|
| Original `cmdline` group | passed | passed | 1 of 2 refused |
| Rerun | passed | 1 of 2 refused | 2 of 2 refused |
| Targeted probes | 0 of 3 refused | 1 of 3 | 2 of 3 |

The reservation limit (`ulimit -v`) was unlimited and `vm.overcommit_memory` was 0.

**What the trace shows.** At 63000, Doppio reserves two regions of 61.5 TiB each. A process has 128 TiB. The first region was placed with 56.1 TiB free below it and 10.4 TiB above it. The total free space was enough, and each piece was too small for the second region.

**The mechanism.** Linux starts mappings at a random distance below the top of the address space. `vm.mmap_rnd_bits` sets how far: up to 1 TiB at 28, and up to 16 TiB at 32. Upstream's test requires success whenever 3 TiB is spare, which suits 28 and is too small for 32. The spare space is 5.0 TiB at 63000, 10.8 TiB at 60000 and 49.9 TiB at 40000.

**Reproduced here**, changing that one setting:

| Test | At 28 | At 32 |
|---|---|---|
| 40000, refused | 0 of 400 | 0 of 400 |
| 60000, refused | 0 of 400 | 142 of 400 (36%; 32% predicted) |
| 63000, refused | 0 of 400 | 284 of 400 (71%; 69% predicted) |
| Traced runs that contradict the free-space rule | 0 of 300 | 0 of 300 |
| Upstream's `cmdline` group | 2 of 2 passed | 6 of 6 failed, 2 or 3 failures each, only at 60000 and 63000 |

A gap of 10.4 TiB, as on the VPS, needs a setting of 32 under Linux's usual layout.

**The VPS setting:** read as 32, with `kernel.randomize_va_space` 2, after both runs ([VPS-CONFIG-001](../addenda/VPS-CONFIG-001/ADDENDUM.md)). Neither archive recorded it. The trace shows independently that the diagnostic run had 32. For the original run it is an inference.

**Practical effect.** By this arithmetic, refusals from this cause begin above about 57,000 GiB. The default is 21 GiB.

## DOP-F14 — Two parallel planted cases compile one shared module

| | |
|---|---|
| **State** | Defect confirmed in the source and reproduced as a build failure. It is the **likely** explanation of the VPS result; concurrency there was not recorded. |
| **Gate** | A6e passed on rerun, 119 of 119. The original 118 of 119 is kept. |
| **Where** | `tools/check-planted/planted.py` at `519cff12` |
| **Soundness** | None. It concerns a test of the checking script. |
| **Upstream report** | [Approved](upstream-reports/ISSUES.md) |

**In the source.** The script builds shared modules first, "so that no two of them build it at the same moment". It finds them from the modules each case names. `Cases.BadUsed` is named by no case: it is imported by `Cases.AlsoBad` and `Cases.MainBad`. The cases `also-other-definition` and `other-definition` therefore both compile it. They are neighbours in the list and run in a pool of eight. A scan of all cases finds this one gap only.

**Reproduced here** with two Lake builds shaped like these cases, with start offsets and load:

| `Cases.BadUsed` built before | Rounds | Failed |
|---|---:|---:|
| No | 390 | 8 |
| Yes | 260 | 0 |

Without offsets or load, 150 rounds gave no failure.

**On the VPS.** The case that failed was `also-other-definition`. It stopped at step 2 with "no such file or directory" on `Cases/BadUsed.olean`, where step 6 was required. The case, module and error all match the reproduction. On rerun it reached step 6 as required.

**What stays open.** The VPS logs hold no times that show both builds running together, so the root cause there is inferred.
