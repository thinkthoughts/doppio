# Full soundness replay, 001A3

**State:** final for review, 2026-12-24. Nothing is provisioned, and the full run has not been tried. It would settle A4, A5, A6d and A6f. [RUNBOOK.md](RUNBOOK.md) has the exact steps.

## Recommended host

| | Recommended | Smallest acceptable | Why |
|---|---|---|---|
| RAM | **128 GiB** | 96 GiB | con-leche and Doppio run side by side at about 53 GiB; the build is unmeasured below 64 threads |
| Threads | **32** | 16 | see below |
| Disk | **250 GB SSD** | 200 GB | expected use 60–80 GB; the script needs 140 GB free |
| System | Ubuntu 24.04, x86-64, ordinary user | | the forms test needs Python 3.12 |

**Expected time:** 5–7 hours. Allow a 12-hour window.

## Where the estimates come from

| Quantity | Basis | Estimate |
|---|---|---|
| Source size | measured: 10,838 modules, 2.24 M lines behind both theorems | 1.18 × the lines of `a63db3fe`, the last tree with published figures |
| Build work | published: 46 min at 64 threads for `a63db3fe`, at most 49 core-hours | at most 58 core-hours; up to 3.6 h on 16 threads |
| Useful threads | measured: longest import chain 159 modules, median 54 modules per level; heaviest chain holds 3.5% of all lines | gains flatten beyond about 32 threads |
| Build memory | published: 62 GiB at 64 threads | expected lower with 16 threads; unmeasured |
| Export | published: 9.0 GB, 11 min, 20 GiB RAM | 11 GB, 13 min, 24 GiB |
| con-leche, twice | published: 13 and 12 min, 31 GiB, 8 workers | 15 min each, 37 GiB |
| Doppio beside it | published: 5 min, 13.5 GiB | 6 min, 16 GiB |
| Lean kernel on the export | unpublished; the arena lists 20 min and 5.7 GB for the official kernel on the 6.3 GB Mathlib export | 35–60 min |
| Our sealed Doppio run | the export held in memory plus Doppio | 27 GiB |
| Compiled files | measured on con-leche: 5.2 kB per source line | 12 GB; 35 GB allowed, since proofs may be denser |

The scaled figures assume cost grows with lines of source. The current binary's tree differs in content, so treat them as planning values.

**Threads and money:** build work dominates and is roughly constant in core-hours, so 32 threads costs about the same per build and finishes sooner. The approved host has 32; the later steps are mostly single-threaded.

## Approval and cost

Approved by the reviewer for planning on 2026-12-24: **Hetzner CCX53, a 12-hour window and a €40 ceiling.** Provisioning waits for a separate go-ahead.

| Condition | State |
|---|---|
| Reconciliation complete | Met |
| Live price confirmed | Read from [Hetzner's page](https://www.hetzner.com/cloud/general-purpose/) on 2026-12-24, in a stored copy; confirm in the console when ordering |
| Resource available | **Open.** The page's text calls every plan "currently unavailable", which may be hidden template text. The console settles it. |
| Account limit allows 32 dedicated vCPUs | **Open.** The console shows it. |

| CCX53: 32 vCPU, 128 GB, 600 GB disk | Per month | Per hour | 7 hours | 12 hours |
|---|---:|---:|---:|---:|
| **Helsinki** (recommended) | €453.49 | €0.7267 | €5.09 | €8.72 |
| Nuremberg | €533.99 | €0.8550 | €5.99 | €10.26 |

- Prices exclude VAT. Hetzner's page gives one hourly price without a location; it is matched here to the lowest monthly price. The Nuremberg hourly price is from [eucloudcost.com](https://www.eucloudcost.com/providers/hetzner/).
- The €40 ceiling covers a full repeat at either location. Upstream warns that a con-leche run may hang, so treat the ceiling as a hard stop.
- A host left running is the main cost risk. Delete it once the evidence archive is copied and its digest checked.
- Fallback, outside this approval: AWS r7a.4xlarge, listed at $1.2172 an hour, or $14.61 for 12 hours, plus a disk ([cloudpricer.io](https://www.cloudpricer.io/compute/aws/r7a.4xlarge)).

## Lessons from the VPS

- **Reservations.** The refusals in DOP-F13 begin at sizes near 57,000 GiB, far above the default 21. `replay.sh` still checks the default on a small file before the hours of building, and records `vm.mmap_rnd_bits`.
- **`planted.py`.** It can fail by chance (DOP-F14). Keep any failed first result and rerun it once.
- **Disk.** The VPS fell to 8 GB free during the diagnosis, so the larger host needs its own disk.

## Pins

| Item | Pin |
|---|---|
| Doppio | `519cff12133ef034313107a7b46c8822be52f905` |
| con-leche, Kraken | `e3f386afa3429c9cae6e8f1280710eb23a120683`, `f354d1e3462ad3c6d4c8a66fa336ea7d6ed831e0`, both enforced by `check.sh` |
| Lean 4.37.0 archive | SHA-256 `7b808df6098591a7f3ce1d473e7a6d55043683fc9fb35242db744ce871f25a43`, commit `8ace68f13a4e75a6379035dc8cb6366221ca8c1d` |

The Lean digest is of the file we downloaded on 2026-12-24 over HTTPS. We found no published digest to compare it with.

## What it captures

`replay.sh` runs upstream's `check.sh --lean-kernel` from nothing, the byte-layer check and the forms test at 100 cases per form, then adds our own readings. Files are under `evidence/attempt-N/`.

| Item | File |
|---|---|
| Theorem statements as Lean prints them, and `#print axioms` | `check-1/theorem*.log`, `statement-as-read-1.txt` |
| con-leche's verdict and statement comparison, Lean kernel's verdict | `check-1.log`, `check-1/` |
| Axioms, declaration counts, targets, digest of the export, by our own parser | `export-inventory.json` |
| Byte layer regenerated from the binary | `A6f-bytes-layer.log` |
| Processor and decoder tests | `A6d-forms.log`, `processor.tsv`, `decoder.txt` |
| Doppio on its own proof, sealed input, judged by the study's rules | `doppio-sealed.json` |
| Memory and disk every 10 seconds; host settings | `usage.txt`, `peaks.txt`, `environment.txt` |

Doppio accepting its own proof is corroboration only. con-leche is a related engine. The strongest results here are Lean's build and `leanchecker`, and those two share Lean's kernel. An unrelated engine enters in 001C.

## Provisioning and running

[RUNBOOK.md](RUNBOOK.md) has the exact steps, the recovery table and the meaning of each exit code.

## Tested so far

Rehearsals on the developer host, with the real binary, a real small Lean export and a stand-in for upstream's scripts. The log is [rehearsal/](rehearsal/).

| Case | Outcome |
|---|---|
| All stages succeed | every gate marked, exit 0 |
| con-leche goes silent | stopped, one more try with one worker, A4 `RESUMED`, exit 3 |
| A checker refuses, or gives no verdict | `DEVIATION`, exit 1; `INCONCLUSIVE`, exit 3 |
| Interrupted, then resumed | evidence of both attempts sealed; A4 `RESUMED` |
| Killed, then resumed with `--fresh` | the leftover process is named first; then built from nothing |
| Hang-up signal | the run goes on |
| The time window ends during `check.sh` | `NOT_RUN`, evidence sealed, exit 3 |
| Retrieval, also of a damaged archive | checked; the damaged one is reported as wrong |

**With upstream's real files:** the setup stage ran in full (downloads, binutils build, scratch clone, small-file check). Upstream's own `check.sh` was interrupted during its build after 461 compiled files and went on after `--resume` to 553. Only the size limits of the preflight were lowered for this, in a test copy, because the developer host is small.

**Unmeasured until the real run:** the full build, the byte-layer check and the forms test at 100 cases, with their times and memory on this host.
