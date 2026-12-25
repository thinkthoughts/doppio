# RLT-DOP-001A-HC-001 — Harness corrections and evidence separation

**Registered 2026-12-24, before implementation.** Branch `rlt-dop-001a-hc1`, from `rlt-dop-001a` at `5055a3fd`. It works inside stage 001A. It accepts nothing, starts no later stage and leaves every earlier seal, criterion and decision as written. `registration.json` holds the pins and all controls.

## The two outstanding harness defects

The research record holds two outstanding harness findings, both confirmed by the reviewer and posted upstream. No record names a separate defect in the Arena script itself (`check-arena.py`), so these two are taken as the ones meant.

| Finding | Where | Defect | Upstream |
|---|---|---|---|
| **DOP-F13** | `checker/start-tests/run.py`, `g_cmdline` | The test requires a reservation to succeed when 3 TiB is spare. With `vm.mmap_rnd_bits` 32, Linux may place mappings up to 16 TiB lower. A correct run is then reported as FAILED. | [#2](https://github.com/leanprover/doppio/issues/2), open |
| **DOP-F14** | `tools/check-planted/planted.py` | A module that two parallel cases reach only through imports is left out of the modules built first. Both may compile it at once, and a right `check.sh` is reported as wrong. | [#3](https://github.com/leanprover/doppio/issues/3), open |

**New, found while reading for F13:**

| Finding | Where | Defect |
|---|---|---|
| **DOP-F15** | the same condition | The branch that requires a refusal once two regions fill the address space is never reached, because the band above it takes the same sizes. At `--work-gib 65536` any of the statuses 0, 1, 3 and 125 passes. |

It lies in the condition that F13 corrects, so one patch covers both, with controls of its own.

## What they mean for the contract

- Both F13 and F14 are **false alarms of a test**. They can fail a right binary or a right `check.sh`. Exception RX-001 covers F13 on the VPS and stays as written.
- F15 is the other kind: a **missed check**. It could pass a wrong answer at one size.
- The theorem lets `mmap` fail, so none of the three touches soundness.
- A6c and A6e are gates of 001A on *upstream's* tests. Results of corrected tests are recorded beside them and replace nothing.

## Proposed corrections

Kept as patch files. The harness applies them to a disposable copy of upstream's files, whose digests are checked first. Upstream's files in this repository stay unchanged.

- **F13 and F15:** one rule for a size of N GiB. Success is required while 2N GiB leaves at least 17 TiB below 2^47 (16 TiB of randomisation and 1 TiB for what is mapped already). A refusal, "cannot map memory", is required once 2N GiB reaches 2^47. Between the two, either of these outcomes passes, and nothing else does.
- **F14:** the modules built first are found by following imports, and the script prints them.

## The five categories

| Category | PASS means | It rests on |
|---|---|---|
| **BUILD** | the recorded source assembled and linked in all five registered rebuilds | build rows |
| **IDENTITY** | source tree, five rebuilds, committed file and tested executable all have the registered digests | build rows and the digest of the tested executable |
| **PROOF** | Lean's kernel accepted `Doppio.sound` and `Doppio.safe` from nothing, with the three registered axioms | a sealed archive of the registered `replay.sh`, given with its digest |
| **CORRESPONDENCE** | the digest named in that checked statement is the digest of the tested executable | PROOF, and the statement in the same archive |
| **AGREEMENT** | on every registered input, Doppio and con-leche agree or differ only as registered | sealed runs of both |

Rules:

1. Each category is judged from raw records alone. A stored verdict is never read back.
2. Absent, incomplete, contradictory or altered evidence gives **INCONCLUSIVE**.
3. FAIL is kept for evidence that contradicts the claim.
4. PROOF never follows from a digest, a source text or Doppio's own acceptance of its proof.
5. The overall exit is 0 only if all five are PASS, 1 if any is FAIL, otherwise 3.
6. Measurements enter no category.
7. A PASS here is a study result. `rlt_rv_admitted` stays false.

**One dependency:** CORRESPONDENCE is stated for the executable in the sealed runs. Without runs it is INCONCLUSIVE.

### Classes of one comparison

| Doppio | con-leche | Class | Effect |
|---|---|---|---|
| 0 | 0 | AGREE_ACCEPT | counts |
| 1 | 1 | AGREE_REJECT | counts |
| 1, 2 or 3 | 1 or 2, one of them a decline | BOTH_REFUSE | allowed on inputs registered "refuse", listed apart |
| 2 or 3 | 2 | BOTH_DECLINE | allowed where registered |
| 2 or 3 | 0 | COVERAGE_GAP | allowed where registered |
| 0 | 1 or 2 | **SOUNDNESS_ALARM** | FAIL. It contradicts what the theorem promises. |
| 1 | 0 | **DISAGREE_REJECT** | FAIL. A genuine disagreement, outside the theorem. |
| anything else | | **HARNESS_FAILURE** | INCONCLUSIVE. A signal, a time limit, status 125, a missing verdict line, a wrong file. |

An unregistered decline or gap gives INCONCLUSIVE. Rows registered "unspecified" count only through SOUNDNESS_ALARM and HARNESS_FAILURE; their other outcomes are listed.

Doppio and con-leche are related engines (RA-5). Agreement on a finite corpus is an observation and supports no claim about other inputs.

## Arena corpus

`corpus/corpus.json`, SHA-256 `bc99fe44…5e29`, 299 inputs. `make_corpus.py` built it twice with equal bytes.

| Set | Inputs | Registered expectation for Doppio |
|---|---:|---|
| `arena` | 238 | the archived December 2026 round: 135 accepted, 95 rejected, 8 declined by name |
| `frozen` | 31 | the controls of 001A, as in `controls.json` |
| `mut` X01–X23 | 21 | defective copies of one accepted export: **never 0** |
| `mut` T01–T09 | 9 | copies that the format leaves open: recorded; Doppio may accept only what con-leche accepts |

Four results are reported apart: **correctness** (accepted inputs registered "accept"), **rejection** (inputs registered "refuse"), **performance** (processor and wall time), **resources** (peak memory). The last two come from a separate serial pass over six registered inputs, five repetitions each: the five largest accepted Arena inputs and `frozen:P07`. They are recorded without a threshold.

Mathlib (A7) stays outside. So do instruction counts: this host offers no hardware counters to us, and the published figures stay CLAIMED.

## Acceptance criteria for this candidate

| ID | Criterion |
|---|---|
| HC-A1 | Every control in `registration.json` has its registered outcome. A deviation is reported and stays listed. |
| HC-A2 | On the real evidence of a small host: BUILD PASS, IDENTITY PASS, AGREEMENT PASS, PROOF and CORRESPONDENCE INCONCLUSIVE, exit 3 |
| HC-A3 | Correctness and rejection on `arena` and `frozen` as registered |
| HC-A4 | The run starts from a clean clone at a named commit, as an ordinary user, and seals its evidence |
| HC-A5 | Upstream files, earlier seals, registered criteria and decisions are unchanged |

**HC-A2 is the right end state on a small host.** The proof replay needs the larger host (A4, A5, A6f), whose provisioning is a separate decision.

The candidate stops at the independent acceptance gate.
