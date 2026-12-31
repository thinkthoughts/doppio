# HC-001 amendment 002: ingestion of the proof archive

**PROPOSED, 2026-12-31. It takes effect when the reviewer approves it. Implementation starts after that.** `REGISTRATION.md`, `registration.json`, Amendment 001 and all evidence stay as they are. Controls are in [amendment-002.json](amendment-002.json); the review behind it is [REVIEW-002.md](REVIEW-002.md).

## What it corrects

Registered rule 1 says that each category is judged from raw records alone, and rule 2 that contradictory evidence gives INCONCLUSIVE. `j_proof` in candidate `4c580b2c` takes A4, A5 and UPSTREAM from `gates.tsv`, which holds stored verdicts, and keeps only the last row of each gate.

| ID | Found | Change | Controls |
|---|---|---|---|
| HC-D6 | Four invented files give PROOF, CORRESPONDENCE and the overall exit a PASS | Require the complete set of files that `replay.sh` writes for each stage. Refuse the marker `SYNTHETIC` on the command line. | P17, P34 |
| HC-D7 | A5 is read from `gates.tsv` alone, and every word except DEVIATION passes | Judge A4 and A5 from `check.exit` and from the eight step lines of `check.sh`'s log, each present once. Use `gates.tsv` as a cross-check; a difference gives INCONCLUSIVE. | P18, P19, P24 |
| HC-D8 | Rows of different attempts are combined: an earlier DEVIATION disappears, an old UPSTREAM PASS counts | Read all attempts. A4, A5 and UPSTREAM belong to one build. An earlier A4 or A5 DEVIATION gives INCONCLUSIVE and is named. | P20, P21 |
| HC-D9 | The export that was inventoried is never compared with the one that was checked | Equal SHA-256 in the log's step 4, the inventory and `doppio-sealed.json`. The inventory's own lists of missing names must be empty. | P22, P26 |
| HC-D10 | A deviation of A6f, or Doppio rejecting its own proof, goes unmentioned | INCONCLUSIVE, with the gate named | P23 |
| HC-D11 | Lenient reading: a missing rehearsal line passes, duplicate manifest entries pass, a form feed splits a row, another JSON shape stops the program | Exact line grammar, line feeds only, unique entries, typed fields | P25, P27, P28, P30 |
| HC-D12 | The harness commit of the replay is recorded and never read. `--replay-sha` may be computed from the very file it should check. | Pin the approved replay commit. Take the seal row (name, archive digest, manifest digest, file count) as printed on the host; accept only a `-final` archive. | P29, P32, P33 |
| HC-D13 | A **false refusal**: when the inventory runs in a later attempt than the build, the log is looked for in the wrong attempt | Follow the attempt that made the build | P31 |
| HC-D14 | `test_corrections.py` reports C13-7 as a deviation when `--bits` is absent or is neither 28 nor 32; its help promises NOT_RUN | NOT_RUN | C13-8 |

## Erratum to the text on DOP-F15

The registration says that at 65536 "any of the statuses 0, 1, 3 and 125 passes". This is right for the set the test allows. The general check in `traced` still demands a matching verdict line for 0 to 3. So a wrong verdict **with** its line passes, and so does 125 with another message, while a silent exit 0 is caught. Controls C15-3 and C15-4 show this with real planted binaries.

## A registered control that would change

**P16** (A5 NOT_RUN, expected PROOF PASS) describes an archive that the registered `replay.sh` cannot write honestly: it always passes `--lean-kernel`, and `check.sh` then prints CHECKED only after step 8 ended with 0. A4 PASS beside A5 NOT_RUN is therefore a contradiction. Proposed: INCONCLUSIVE. This is the reviewer's decision; the acceptance criterion that A5 may stay open for stage 001A is a separate rule and stays.

## What stays outside

A digest identifies a file. An archive forged with care, by someone who writes every file consistently, can still pass. The remedy is procedural: the reviewer takes the seal row from the host's own console before the transfer, and the evidence names the host and the operator.

## Acceptance of the changed harness

| ID | Criterion |
|---|---|
| HC-A6 | Every control of the registration and of amendments 001 and 002 has its registered outcome, with P16 as decided |
| HC-A7 | For each new rule, a copy of `dopv.py` without that rule makes its control deviate |
| HC-A8 | Reassessing the sealed evidence `full` and `reuse` gives the same five results as `4c580b2c` |
| HC-A9 | The rehearsal archive stays INCONCLUSIVE |
| HC-A10 | Every file sealed before this amendment is unchanged |

The result is a new candidate commit. It stops at its own independent acceptance gate.

## Second proposal, separable: A6d and A6f on the VPS

Reviewer decisions 5 and 6 place A6d (100 cases per form) and A6f on the larger host. Measured on the pinned tree, they need a small part of it:

| Gate | Modules behind it | Share of the 2.24 million lines behind A4 |
|---|---:|---:|
| A6d | 31 of 10,838 | 0.3% |
| A6f | 215 of 10,838 | 2.8% |

`replay.sh` runs them only after `check.sh` has finished, and its preflight asks for 16 threads and 88 GiB. The proposal is a separate script, `vps/small_gates.sh`, registered before it is written, with the same pass conditions as in `replay.sh`: all 170 forms, 17,000 cases agree, 100 of 100 planted differences reported; and `bytes-layer: PASS`. It starts from a fresh clone at the pinned commit. A6d needs Python 3.12 beside the system's 3.10. `replay.sh` stays unchanged, so its pinned digest stays valid.
