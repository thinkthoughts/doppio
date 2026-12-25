# Full soundness replay, 001A3

**State:** final for review, 2026-12-24. Nothing is provisioned, and the full run has not been tried. It would settle A4, A5 and A6f.

## Recommended host

| | Recommended | Smallest acceptable | Why |
|---|---|---|---|
| RAM | **128 GiB** | 96 GiB | con-leche and Doppio run side by side at about 53 GiB; the build is unmeasured below 64 threads |
| Threads | **16** | 8 | see below |
| Disk | **250 GB SSD** | 200 GB | expected use 60–80 GB; the script needs 140 GB free |
| System | Ubuntu 22.04 or 24.04, x86-64, ordinary user | | |

**Expected time:** 5–7 hours on 16 threads. Allow a 12-hour window.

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

**Threads and money:** build work dominates and is roughly constant in core-hours, so 32 threads costs about the same per build and finishes sooner. Sixteen is recommended because the later steps are mostly single-threaded.

## Cost

Prices were read on 2026-12-24 from price-comparison sites. Confirm them with the provider before ordering.

| Option | Host | Price per hour | 7 hours | 12-hour window |
|---|---|---:|---:|---:|
| **A. AWS r7a.4xlarge** | 16 vCPU, 128 GiB, disk extra | $1.2172 | $8.52 | $14.61 |
| **B. Hetzner CCX53** | 32 vCPU, 128 GB, 600 GB disk included | €0.8550 | €5.99 | €10.26 |

- Sources: [cloudpricer.io](https://www.cloudpricer.io/compute/aws/r7a.4xlarge) for A (cheapest region), [eucloudcost.com](https://www.eucloudcost.com/providers/hetzner/) for B. Tax is left out.
- A also needs a 250 GB volume. For a 12-hour window we expect under $1; this figure is our estimate.
- **Suggested ceiling: $40 or €40**, enough for one full repeat. Upstream warns that a con-leche run may hang, so set the ceiling as a hard stop.
- **B is the recommended choice:** more threads, disk included, and a lower price. Its 128 GB is about 119 GiB, which meets the script's 88 GiB check. A uses the processor family of upstream's Mathlib figure, which matters for speed comparisons in 001D and little here.
- A host left running is the main cost risk: B is listed at €533.49 a month. Delete the host once the evidence archive is copied and its digest checked.

## Lessons from the VPS

The VPS is reported to have refused an allocation (DOP-F13). `replay.sh` therefore runs Doppio on a small file right after cloning, before the hours of building. If the host refuses the default reservation, it stops there.

## Pins

| Item | Pin |
|---|---|
| Doppio | `519cff12133ef034313107a7b46c8822be52f905` |
| con-leche, Kraken | `e3f386afa3429c9cae6e8f1280710eb23a120683`, `f354d1e3462ad3c6d4c8a66fa336ea7d6ed831e0`, both enforced by `check.sh` |
| Lean 4.37.0 archive | SHA-256 `7b808df6098591a7f3ce1d473e7a6d55043683fc9fb35242db744ce871f25a43`, commit `8ace68f13a4e75a6379035dc8cb6366221ca8c1d` |

The Lean digest is of the file we downloaded on 2026-12-24 over HTTPS. We found no published digest to compare it with.

## What it captures

`replay.sh` runs upstream's `check.sh --lean-kernel` from nothing, then adds our own readings.

| Item | File |
|---|---|
| Theorem statements as Lean prints them, and `#print axioms` | `theorem.log`, `theoremAlso.log`, `statement*.log` |
| Axioms, declaration counts, targets, digest of the export, by our own parser | `export-inventory.json` |
| con-leche's verdict and statement comparison | `con-leche.log`, `comparison.log` |
| Lean kernel's verdict | `leanchecker.log` |
| Doppio on its own proof, sealed input, judged by the study's rules | `doppio-sealed.json` |
| Byte layer regenerated from the binary | `A6f-bytes-layer.log` |
| Memory and disk every 10 seconds | `usage.txt`, `peaks.txt` |

Doppio accepting its own proof is corroboration only. con-leche is a related engine. The strongest results here are Lean's build and `leanchecker`, and those two share Lean's kernel. An unrelated engine enters in 001C.

## How to read the end

| Result | Meaning |
|---|---|
| `CHECKED`, with the statement and three axioms as registered | A4 holds on that host |
| `NOT CONFIRMED` (exit 3) | INCONCLUSIVE: a second checker gave no answer |
| `FAILED` | a deviation; keep everything and stop |
| con-leche silent for much longer than the build | stop it; rerun by hand with `./check.sh --incremental --jobs=1`, recorded as a separate attempt |

## Before provisioning

1. Approve the host size, budget and time window.
2. Run `replay.sh --work DIR --preflight` on the host.
3. Decide whether to keep the 11 GB export. 001C would need it again; its digest is recorded either way.

**Tested so far:** the script's syntax, its early allocation check, and its inventory and sealed-run steps on small exports.
