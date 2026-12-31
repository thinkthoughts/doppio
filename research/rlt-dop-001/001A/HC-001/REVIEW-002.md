# HC-001 review 002: evidence, criteria, host, archive ingestion

**2026-12-31, by Claude, on candidate `4c580b2c95d3cc021dc0ce5002bd9489f12949d9`.** The candidate's code, evidence and registrations are unchanged. Claude also wrote the candidate, so this is a self-review. Independent acceptance remains the VPS run and the reviewer's decision. 001A is **not accepted**.

## 1. Evidence, harness and criteria

| Checked today | Result |
|---|---|
| Files outside `research/` against `519cff12` | identical |
| Registration, corpus and Amendment 001 since they were committed | identical |
| Earlier 001A files | identical; `ROADMAP.md` gained two rows |
| `evidence/MANIFEST.sha256` | 98 of 98 files, digest `c96285ed…0c75` as reported |
| Runs `full` and `reuse`, assessed again from their raw records | byte-identical to the sealed `results.json`, exit 3 |
| Archive of run `reuse`, packed again from the repository | digest `a1202be7…a339` as reported |

| Criterion | State |
|---|---|
| HC-A1 controls | 54 of 54 and 14 of 14 as registered, by the developer. The controls themselves leave the gaps of section 3. |
| HC-A2 five results on a small host | holds |
| HC-A3 correctness and rejection | holds |
| HC-A4 clean clone, ordinary user, sealed | holds at `7b404306`. The candidate `4c580b2c` differs in two lines of `hc_accept.sh` (a comment, a disk threshold), so **the VPS run is the first one at the exact candidate**. |
| HC-A5 earlier files unchanged | holds |

**Two smaller findings.** The first attempt, `evidence/attempts/run1`, keeps 2 of the 9 files in its own manifest (`agreement.jsonl` and `build.json`); the build logs, measurements and `agreement-meta.json` are absent. The report says the run is kept, so "kept in part" is more exact. And `test_corrections.py` gives a false deviation when `--bits` is absent (HC-D14, reproduced).

## 2. The upgraded VPS: 32 GB, 8 cores

| Work | Need | On 32 GB, 8 cores |
|---|---|---|
| **HC-001 acceptance** | 7 GiB available, 34 GiB free disk | **Fits.** Ready now. |
| **A6d**, 100 cases per form | 31 modules; Python 3.12 | **Expected to fit.** About 3 h were projected on 2 threads, so under 1 h if it scales. Needs a script (Amendment 002, second proposal). |
| **A6f**, byte layer | 215 modules | **Likely to fit; memory still to be measured.** One module, `PinData_7dff9c53`, was killed on our 7.8 GiB host at 5.9 GiB and growing. |
| **A4**, `check.sh` | con-leche about 37 GiB beside Doppio about 16 GiB | **Exceeds the host.** About 53 GiB together. |
| A4's build alone | at most 58 core-hours, about 7 h on 8 cores | Time is acceptable. Memory at 8 threads is unpublished (62 GiB at 64 threads). |
| A4's export alone | about 24 GiB | Tight |
| **A5**, `leanchecker` on the export | unpublished | Needs the export of A4 |
| Doppio on its own proof, sealed | about 27 GiB | Tight |

These figures scale upstream's published ones for an earlier tree; `replay/REPLAY-PLAN.md` has their basis.

- **Conclusion:** the upgrade settles HC-001 and probably A6d and A6f. A4 and A5 still need the larger host, with 96 to 128 GiB. RAM decides this; cores do not. Upstream's own workflow uses 8 build threads and 4 con-leche workers.
- **Swap** would have to carry over 20 GiB while two checkers read at random, on a host that holds other studies. I advise against it.
- `replay.sh` refuses this VPS by design (16 threads, 88 GiB). Those limits should stay.
- Free disk, Python version and `vm.mmap_rnd_bits` after the upgrade are unknown to me. VPS-002 reads them first.

## 3. Ingestion of the proof archive

**Result: the ingestion at `4c580b2c` can accept falsely. It should not be used for PROOF or CORRESPONDENCE.** Today's results are unaffected, because no replay archive exists and both categories are INCONCLUSIVE.

`review-002/ingestion_probes.py` gives the unmodified `dopv.py` fifteen synthetic archives:

| Probe | Archive | Answer now | Should be |
|---|---|---|---|
| R0 | four invented files | **PASS, exit 0** | INCONCLUSIVE |
| R1 | A5 marked PASS, log says Lean's kernel exited 1 | **PASS, exit 0** | FAIL |
| R2 | A5 marked PASS, log has no step 8 | **PASS, exit 0** | INCONCLUSIVE |
| R3 | A4 and A5 DEVIATION in attempt 1, A4 PASS in attempt 2 | **PASS, exit 0** | INCONCLUSIVE |
| R4 | UPSTREAM PASS only from an earlier attempt | **PASS, exit 0** | INCONCLUSIVE |
| R5 | inventory of another export | **PASS, exit 0** | INCONCLUSIVE |
| R6 | A6f deviates and Doppio's own run deviates | **PASS, exit 0** | INCONCLUSIVE |
| R7 | A5 status `GARBAGE` | **PASS, exit 0** | INCONCLUSIVE |
| R8 | no rehearsal line | **PASS, exit 0** | INCONCLUSIVE |
| R9 | inventory lists a missing target | **PASS, exit 0** | INCONCLUSIVE |
| R10 | manifest contradicts itself | **PASS, exit 0** | INCONCLUSIVE |
| R11 | form feed hides an A4 DEVIATION | **PASS, exit 0** | FAIL |
| R12 | harness commit of zeros | **PASS, exit 0** | INCONCLUSIVE |
| R13 | inventory of another JSON shape | program error | INCONCLUSIVE |
| R14 | honest run, inventory after a resume | INCONCLUSIVE | PASS |

- **Reachable without any forgery:** R4, through a stage archive of the real `replay.sh`; R6; and the hidden DEVIATION of R3, when a `--fresh` attempt passes after a failed one. R14 would refuse an honest run. The others need a damaged or altered archive, or a fault in `replay.sh`.
- **R0 has a practical side:** the self-test leaves such archives in `<work>/selftest/synthetic-*.tar.gz`.
- **Cause:** `j_proof` reads the stored verdicts of `gates.tsv`, against registered rules 1 and 2, and looks at little of the raw record beside them.
- **Correction:** [AMENDMENT-002.md](AMENDMENT-002.md), proposed and not implemented.

## 4. DOP-F15

The finding holds, with a sharper statement than the registration's. Upstream's test passes four planted faults at size 65536; both the swapped conditions and the HC-001 patch catch all four. Upstream's `main` was still at `519cff12` on 2026-12-31. The draft is [upstream-drafts/DOP-F15-unreachable-branch.md](upstream-drafts/DOP-F15-unreachable-branch.md). It is unposted.

## 5. Decisions for the reviewer

| No. | Decision | My recommendation |
|---|---|---|
| 1 | Approve Amendment 002 for implementation | yes |
| 2 | P16: A5 NOT_RUN beside A4 PASS becomes INCONCLUSIVE | yes |
| 3 | Run HC-001 on the VPS now at `4c580b2c`, with archive ingestion outside its scope | yes |
| 4 | Move A6d and A6f to the VPS | yes |
| 5 | Post DOP-F15 as an issue of its own | yes, once the evidence commit is public |

Provisioning, 001A acceptance and 001B are outside all five.
