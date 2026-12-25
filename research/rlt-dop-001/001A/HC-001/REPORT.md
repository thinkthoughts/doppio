# RLT-DOP-001A-HC-001 — Developer report

**2026-12-24. Developer candidate, stopped at the independent acceptance gate.** Registered at `e774f98b`, amended at `5aac2c08`, both before the code they govern. Implementation replayed at `7b404306`. 001A is **not accepted**.

## Result

| Category | Result here | Why |
|---|---|---|
| BUILD | **PASS** | five rebuilds, each exit 0 |
| IDENTITY | **PASS** | source, five rebuilds, committed file and tested file: `ad803a39…17bfa` |
| PROOF | **INCONCLUSIVE** | the proof replay (A4, A5) needs the larger host, which is not provisioned |
| CORRESPONDENCE | **INCONCLUSIVE** | rests on PROOF |
| AGREEMENT | **PASS** | 299 registered inputs, two related checkers, no disagreement |

Overall exit 3, as registered in HC-A2.

## Baseline confirmed

| Item | Value |
|---|---|
| Doppio, upstream and fork `main` | `519cff12133ef034313107a7b46c8822be52f905` |
| Research branch before this work | `rlt-dop-001a` at `5055a3fd3e2a03aa223c1fed08970adaa2f82562`, where the reviewer recorded the two upstream issues |
| Upstream `release-20261224` | `83734e6c1ea9fd9afcfa489e7d4fb64cebf7ac47`: the same binary digest, `run.py`, `planted.py` and `check.sh`. It carries Kraken inside the repository. |
| Binary | `ad803a392c206e5ace44983dac0fac5e2b6b59371b280e47b41e69c58fa17bfa`, 4,997,416 bytes |
| con-leche | `e3f386afa3429c9cae6e8f1280710eb23a120683`, executable `0ff311dafa24cf878936db13522187dbd97c9bad90a9649bcc91badf4a30d61e` |
| Kraken, Lean, binutils | `f354d1e3…31e0`; 4.37.0, commit `8ace68f1…8c1d`; 2.41 |

The release has the same binary, so binary results here speak about that file too. Its proof tree differs in where Kraken lies, and it was neither built nor replayed.

## The corrections

| Finding | Before | After |
|---|---|---|
| **DOP-F13** at 32 bits of randomisation | 0 of 6 groups passed, failures at 60000 and 63000 only | 12 of 12 passed |
| at 28 bits | passes | 4 of 4 passed |
| **DOP-F15**, new: at size 65536 any of four statuses passed | the strict branch was out of reach | "cannot map memory" is required, and seen |
| **DOP-F14** | `Cases.BadUsed` built by two parallel cases | built first; 9 of 9 runs scored 119 of 119 |

The corrections keep the tests strict. With address space limited to 100 GiB, the corrected F13 test still reports 18 failures. Against a `check.sh` that accepts everything, the corrected F14 test reports 90 wrong cases.

They exist as patches, applied to a disposable copy. Upstream's files are unchanged, exception RX-001 stands, and the 001A results of the original tests stand. DOP-F15 is unreported upstream.

## Controls

| Set | Result |
|---|---|
| Harness controls | 54 of 54 as registered, in both runs |
| Correction controls | 14 of 14 across the runs. One host setting shows 12 or 13 of them, and the others are NOT_RUN there. |

## Arena corpus

| Set | Inputs | Both accept | Both reject | Both decline |
|---|---:|---:|---:|---:|
| Arena, good | 140 | 135 | 0 | 5 |
| Arena, bad | 98 | 0 | 95 | 3 |
| Frozen controls | 31 | 13 | 12 | 6 |
| Defective copies | 21 | 0 | 21 | 0 |
| Copies the format leaves open | 9 | 4 | 5 | 0 |

- **Correctness:** 135 of 140 good Arena inputs accepted, 5 declined by name.
- **Rejection:** 95 of 98 bad Arena inputs rejected and 3 declined. No bad or defective input was accepted.
- con-leche declines the same 8 Arena files as Doppio. This is what related engines would show, and it adds no independent view of those files.
- Agreement on 299 inputs is an observation about 299 inputs. It is no part of the soundness argument.

## Performance and resources, recorded apart

Median of five runs, one at a time, 2-thread virtual machine, run `reuse`. No threshold, no category.

| Input | Doppio CPU | con-leche CPU | Doppio memory | con-leche memory |
|---|---:|---:|---:|---:|
| `grind-ring-5` | 0.176 s | 1.647 s | 299 MiB | 138 MiB |
| `ite-taken-branch` | 0.454 s | 18.162 s | 395 MiB | 1161 MiB |
| `loop-unfolded-once` | 0.093 s | 0.397 s | 307 MiB | 34 MiB |
| `short-circuit-and` | 0.725 s | 15.908 s | 555 MiB | 910 MiB |
| `init-prelude` | 0.071 s | 0.278 s | 245 MiB | 36 MiB |
| `frozen:P07` | 0.024 s | 0.014 s | 154 MiB | 25 MiB |

Largest memory in the whole corpus: Doppio 4.5 GiB (`gf3-matrix-product`), con-leche 5.6 GiB (`magma-list-deep-n36`). Small inputs cost Doppio more than con-leche, because it sets up its work region first. Upstream's published instruction counts stay CLAIMED: this host gives us no hardware counters, and Mathlib (A7) stays separate.

## Problems met on the way

| ID | What | Outcome |
|---|---|---|
| HC-D1 | The first draft of the harness could give PROOF PASS although Lean's kernel had rejected the export | found by review, registered, fixed, control P15 |
| HC-D2 | IDENTITY leaned on a SHA-1 tree id for the committed file | SHA-256 added, control B7 |
| HC-D3 | Our older parser stopped on 100,000 nested brackets | handled in the new harness; the sealed file is unchanged |
| HC-D4 | con-leche was killed for memory in the first run, beside another test | classed as harness failure, not as disagreement; run kept in `evidence/attempts/run1` |
| HC-D5 | The script asked for 4 GiB with `--reuse`; the run used 4.9 | raised to 6 after the replay. Beside one comment, that is the script's only change since `7b404306`. |

## Limits

- One developer host. The independent run is the next step.
- PROOF PASS and CORRESPONDENCE PASS have been seen only with a synthetic archive in the self-test. A real one does not exist yet.
- The harness trusts the archive digest it is given, and trusts that a sealed replay archive was made honestly. A digest identifies a file and says nothing about how it came to be. Root, and hostile processes of the same account, stay outside its protection.
- CORRESPONDENCE compares digests with the checked statement. Whether that statement means what it should is stage 001B.
- The stand-in controls (G2–G6, G9–G12, G19) ran real stand-in programs, and their digest was then set to the registered one.
- The tested system is Ubuntu 24.04 with Python 3.10 and LLVM 14. The VPS will be the first run on 22.04.

## Unresolved

| Item | Needs |
|---|---|
| Independent acceptance of HC-001 | the VPS run in [RUN.md](RUN.md) |
| A4, A5, A6f and A6d at 100 cases | the larger host: 32 threads, 128 GB, about 250 GB of disk, a separate go-ahead |
| DOP-F13, DOP-F14 upstream | #2 and #3; #2 was read as open without an answer on 2026-12-25 |
| DOP-F15 upstream | the reviewer's decision |
| Release `83734e6c` as a subject of its own | the reviewer's decision; the registered baseline stays `519cff12` |

## Evidence

`evidence/MANIFEST.sha256` lists every file under `evidence/`.  `both-settings` and `planted-first` hold earlier correction runs. `evidence/developer/full` and `reuse` are the unpacked archives of the two runs, each with its own manifest. `RESULTS.json` is the machine-readable result of run `reuse`.

| Run | Setting | Time | Archive SHA-256 |
|---|---|---|---|
| `full`, everything built anew | 28 bits | 26 min | `7f9b202bca1cc1d0708518c36e5a8345d72a03ef2815a0b2191168b10441b9c2` |
| `reuse`, as planned for the VPS | 32 bits | 20 min | `a1202be7c5f25671be2cac414a009984c8703b3d41f15bfef0c49b2d7e7ca339` |
