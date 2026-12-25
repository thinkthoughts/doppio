# Findings DOP-F13 and DOP-F14

Phase 0 used F-01 to F-12, and 001A used R-1 to R-8. F-13 and F-14 were free, in this repository and in RLT-RV. `DOP-F13` and `F-13` name the same finding.

## DOP-F13 — Allocation failure in the start tests on the VPS

| | |
|---|---|
| **State** | Registered from the reviewer's report; evidence not inspected here |
| **Reported** | A6c deviated on the VPS, and `ENOMEM` is confirmed |
| **Open** | Why Linux refused the memory |
| **Effect** | A6c stays a deviation |
| **Soundness** | No logical violation shown. The theorem lets `mmap` fail. |

Upstream's text says a refused mapping ends the run with status 125, "nothing checked". The archive should show whether that happened. A status 0 after a refused mapping would be a different and serious finding.

Needed from the archive: the test group and case, the call that failed and its size, the `--work-gib` value, `ulimit -v`, `vm.overcommit_memory`, `vm.max_map_count`, any container memory limit, and free memory and swap at that moment.

Two places in the start tests expect a large reservation to succeed, so they are the first to compare: an address-space limit of 50 GiB in `errors`, and `--work-gib` values of many thousands in `cmdline`.

## DOP-F14 — Two parallel planted cases compile one shared module

| | |
|---|---|
| **State** | The overlap is shown in upstream's source and can fail, reproduced here. Its link to the VPS result is **suspected**. |
| **Where** | `tools/check-planted/planted.py` at `519cff12` |
| **Effect** | `planted.py` can report a wrong case although `check.sh` is right |
| **Soundness** | None. It concerns a test of the checking script. |

**In the source.** The script builds shared modules first, "so that no two of them build it at the same moment". It finds them from the modules each case names. `Cases.BadUsed` is named by no case: it is imported by `Cases.AlsoBad` and `Cases.MainBad`. The cases `also-other-definition` and `other-definition` therefore both compile it. They are neighbours in the list and run in a pool of eight. A scan of all cases finds this one gap only.

**In practice.** Two Lake builds shaped like these cases, with start offsets and load:

| `Cases.BadUsed` built before | Rounds | Failed |
|---|---:|---:|
| No | 390 | 8 |
| Yes | 260 | 0 |

Without offsets or load, 150 rounds gave no failure. The saved failure log names `Cases.BadUsed`: "no such file or directory", on its `.olean`.

**Still open.** Which VPS case scored wrong, and with what message. If it was one of these two with this error, the overlap becomes the likely explanation. Any other case needs another one. One passing rerun fits both.
