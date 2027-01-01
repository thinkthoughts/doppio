# HC-001 amendment 002: registration

**Registered 2026-12-31 on the reviewer's approval of the same day, before implementation.** `controls.json` holds every control; `MANIFEST.sha256` seals both files and the proposal they come from. The proposal (`../AMENDMENT-002.md`, `../amendment-002.json`, commit `0c3d33a3`) stays as published. Where the two differ, this registration counts.

## Reviewer decisions, 2026-12-31

| No. | Decision |
|---|---|
| 1 | Amendment 002 is approved, registered and sealed before implementation; all 21 new controls are run; the original false-acceptance evidence is kept |
| 2 | P16 returns INCONCLUSIVE |
| 3 | HC-001 runs on the VPS at `4c580b2c`, with proof-archive ingestion excluded |
| 4 | A6d and A6f run separately on the VPS, with resource limits and sealed evidence |
| 5 | The seven missing files of `run1` are recorded as unavailable ([record](../evidence-notes/RUN1-UNAVAILABLE.md)) |
| 6 | The review is pushed, and DOP-F15 is posted after its links are confirmed |
| 7 | Each negative control starts from a complete, valid fixture and holds one defect; HC-A7 is confirmed by mutation testing |
| 8 | The A6d count of 170 forms is reconciled with the reported 171 before execution |
| 9 | Acceptance of a synthetic fixture stays strictly apart from acceptance of a genuine replay and from provenance |

001B and larger-host provisioning stay closed. All earlier results and criteria stay, except P16 and the fixture named below.

## Four separate questions

| Question | Answered by | A positive answer means | It leaves open |
|---|---|---|---|
| **Archive integrity** | digests, manifest, seal row | these are the bytes that were sealed | who made them, and how |
| **Evidence provenance** | approved commit, script digest, no rehearsal, no fixture marker, a declared operator | the archive has the form of a run of the approved script, and a named person vouches for it | whether that statement is true: a program cannot check it |
| **Proof validity** (PROOF) | raw output of Lean, con-leche, Doppio and `leanchecker` in the archive | Lean's kernel accepted both theorems from nothing, with three axioms | what the theorem says |
| **Statement correspondence** (CORRESPONDENCE) | the checked statement and the tested executable | the digest in the theorem is the digest of the tested file | whether the statement means what it should: stage 001B |

Integrity and provenance are reported as two results of their own, beside the five categories. PROOF needs both. The five categories and the meaning of the exit status stay as registered.

## Synthetic and genuine

- A fixture carries the word `SYNTHETIC` in its environment record. Only a function argument inside the self-test admits it. The command line has no option for it.
- In that mode the result is labelled `evidence_class: SYNTHETIC-FIXTURE`, and an archive **without** the marker is refused. So neither mode accepts the other's archives.
- On the command line a genuine archive can pass only after the reviewer has pinned the approved replay commit in `replay-pin.json`. It is empty now, so **no archive can give PROOF PASS today.**
- A fixture that passes shows something about the harness alone.

## Rules of the new ingestion

Each check has an identifier. A check that fails gives INCONCLUSIVE, or FAIL where the evidence contradicts the claim (`K-A4-FAIL`, `K-A5-FAIL`, `K-KERNEL`, `K-AXIOMS`, `K-TARGETS`). FAIL counts only if integrity and provenance hold. Any error inside the program gives INCONCLUSIVE.

| Group | Checks |
|---|---|
| Integrity | `I-DIGEST` `I-ENTRY` `I-MANIFEST` `I-COUNT` `I-GRAMMAR` `I-LISTING` `I-FILE` |
| Provenance | `V-FINAL` `V-MARKER` `V-ENV` `V-REHEARSAL` `V-SCRIPT` `V-COMMIT` `V-TREES` `V-OPERATOR` |
| Gates | `K-FILES` `K-GATES` `K-EARLIER` `K-UPSTREAM` `K-BUILD` `K-A4` `K-A4-FAIL` `K-A5` `K-A5-FAIL` `K-A6F` `K-SELF` |
| Raw output | `K-EXIT` `K-CHECKED` `K-STEP1` to `K-STEP7` `K-KERNEL-LINE` `K-KERNEL` `K-RAW-LEAN` `K-RAW-CONLECHE` `K-RAW-COMPARE` `K-RAW-DOPPIO` |
| Export | `K-SHAPE` `K-AXIOMS` `K-TARGETS` `K-MISSING` `K-EXPORT` `K-COUNTS` `K-SELF-EXPORT` |

`gates.tsv` can stop a PASS and never carries one.

## Differences from the proposal

| Control | Change | Why |
|---|---|---|
| P17 | The complete fixture with **one** required file removed, once for each required file | The four-file archive has many defects at once. It is run again beside the controls, as a regression. |
| P20 | Attempt 2 passes in full; only the earlier DEVIATION remains | A5 NOT_RUN was a second defect, and P16 covers it |
| P26 | Missing **targets** only | The older parser treats absent prelude names as a note, and a genuine export may lack some. Refusing them could refuse an honest run. |
| P23 | Two cases: A6f, and Doppio's own run | one defect each |
| P32 | Three cases: archive digest, manifest digest, file count | one defect each |
| S-controls | Added, one or more for each check that the 21 leave without a control of its own | needed for HC-A7 |

## Acceptance

| ID | Criterion |
|---|---|
| HC-A6 | Every control of the registration and of amendments 001 and 002 has its registered outcome, with P16 INCONCLUSIVE |
| HC-A7 | **Isolation:** in every negative control of this amendment exactly one check fires, the one named in `controls.json`. **Mutation:** for every check in the table, a copy of `dopv.py` with that check switched off gives PROOF PASS on at least one of its controls. A mutant that survives is reported. |
| HC-A8 | The sealed evidence `full` and `reuse` gives the same five results, rows and exit as under `4c580b2c` |
| HC-A9 | The rehearsal archive stays INCONCLUSIVE, and the fifteen archives of `review-002` give no false PASS |
| HC-A10 | Every file sealed before this amendment is unchanged |

The result is a new candidate, stopped at its own independent acceptance gate.

## A6d and A6f on the VPS

`vps/small_gates.sh`, from a fresh scratch clone at `519cff12`. Its results stand apart from HC-001 and from A4 and A5.

**The form count.** `FORMS.tsv` and `forms_of_binary.py` list **171** forms. `processor_test.py` leaves out exactly one, `syscall` (operands `-`), which has no meaning in the instruction semantics (its line 260; upstream's README names it too). So **170** forms run on the processor. Our 20-case record agrees: the two lists differ by `syscall` alone. At 100 cases this gives 17,000 processor cases. The decoder test makes 17,500 instructions at seed 1. Both numbers are checked, and so is the difference of the two lists.

| | A6d | A6f |
|---|---|---|
| PASS | exit 0; last line `forms: PASS`; 171 forms listed, 170 tested, difference exactly `syscall`; 17,000 cases agree, 0 differ, 0 did not run; 100 of 100 planted differences reported; 17,500 decoder instructions, 0 differ | exit 0; last line `bytes-layer: PASS` |
| Memory limit, sum over the run's processes | 12 GiB | 20 GiB |
| Time limit | 4 h | 4 h |
| Parallelism | 8 jobs | 2 Lean threads |

- Both stop if the host's available memory falls under 3 GiB.
- A limit that is reached gives **NOT_RUN (limit)**, with the peak recorded. It is no deviation and no PASS.
- Exit 2 of upstream's script ("could not run") is NOT_RUN. Any other miss of the PASS row is DEVIATION.
- Peak memory and time are recorded. Evidence is sealed after each gate.
- Python 3.12 or later is named by `PYTHON312`. Nothing is installed by the script.
- Reviewer decisions 5 and 6 of 2026-12-24 change only in the place where these two gates run.
