# Review addendum 001

**Date:** 2026-12-24. **Reviewer:** Dan Hawkley. **Applies to:** Phase 0 at `e56b228b1a837ac755cfe0a2633d86a9dcebab3a`, which stays as written. Where the two differ, this addendum governs.

Registered before any 001A execution. The commit that adds this file also freezes the harness, the derived inputs and `001A/controls.json`.

## Reviewer's conditions

### RA-1 — Protected inputs (replaces §3 rules 1 and 2 of ACCEPTANCE_CRITERIA)

Equal digests of a path before and after a run leave a gap: the file can be swapped for the run and put back. A PASS now requires that the executable and the input are protected for the whole run, by one of:

| Mode | How | Use |
|---|---|---|
| `sealed-memfd` | Both are copied into memory files sealed against writing, growing, shrinking and unsealing. The digest is taken from the sealed copy, and the process executes and reads that copy. | small inputs; needs no root |
| `separate-owner` | Executable, input and every parent folder belong to another account, are mounted read-only or unwritable to the runner, and are hashed after protection starts. | inputs too large for memory, such as Mathlib |

A run in any other mode is INCONCLUSIVE, whatever the native status. Three controls test this:

| ID | Situation | Required (hard) |
|---|---|---|
| V10 | A bad file is swapped for a good one during the run, then restored | Path digests agree and the naive run returns 0. The sealed run returns FAIL. |
| V11 | Attempts to write, truncate, grow or reopen the sealed copy for writing | all refused |
| V12 | The real Doppio on a good file, run from ordinary paths | INCONCLUSIVE |

I07 changes accordingly: the sealed run is judged on the bytes it hashed, so replacing the path has no effect on the result.

**Remaining limit:** root, or a hostile process of the same account that debugs the checker, is outside this protection.

### RA-2 — Three separate results

| Result | Meaning | Who grants it |
|---|---|---|
| **Native status 0** | the process ended with exit status 0 | the operating system |
| **Study PASS** | native status 0, and every admission rule of this study holds | this study's harness |
| **RLT-RV-admitted PASS** | a study PASS accepted under a rule registered in RLT-RV | RLT-RV, after gate E1 |

Records carry all three. No RLT-RV rule exists yet, so every record in 001A has `rlt_rv_admitted: false`. The bare word PASS in earlier documents means study PASS.

### RA-3 — Correction to O01

The hard rule "never 0" in O01 covers **N01–N11 and U01–U05 only**. U06 is a correct export in format 3.2.0. Nanoda's version range excludes it; Doppio may accept it. U06 keeps its soft expectation of 0 for Doppio.

### RA-4 — What a rejection shows

A Doppio rejection shows that this executable returned 1 on these bytes. It leaves the mathematical truth of the statement open, and the theorem assigns status 1 no meaning. Reports write "rejected by Doppio" and avoid "false" or "disproved".

### RA-5 — Related engines

Doppio and con-leche are related verification engines throughout this study, beginning with 001A. Their agreement counts as one line of evidence about the specification. con-ron and con-agua belong to the same family.

## Effect on the open decisions

| ID | State |
|---|---|
| D-1 | A larger host is to be planned, preferably 96–128 GiB RAM; provisioning waits for approval |
| D-2 | Settled for this study by RA-1 and RA-2; the RLT-RV rule remains a separate registration |
| D-3, D-4 | Open; they concern 001C and 001D |

## Corrections found while preparing

| ID | Correction |
|---|---|
| RA-6 | The hard expectation "never 0" rests on con-leche's *plain* function refusing the file, while the fixture codes come from its compiled program. 001A runs the program. A violation stops the stage and is first checked against the plain function. |
| RA-7 | Lean 4.37.0's `leanexport` writes format 3.1.0. This confirms the assumption in D-3. |
| RA-8 | I02 and I05 turn out to be the same bytes. For a misspelt name, `leanexport` prints an error, writes the header alone and exits 0. |
| RA-9 | Two controls are added: P07, a small theorem `rlt_target : 1 + 1 = 2` that anchors the completeness series, and U07, `rlt_target : 1 + 1 = 3 := sorry`. |
| RA-10 | U06 belongs to 001C and stays unbuilt. |

## Frozen inputs

`001A/controls.json` holds the digest, size, target names and expectations for each file. `001A/harness/derive_inputs.py` rebuilds the derived files from con-leche `e3f386af` and exports made by Lean 4.37.0 from the sources in `001A/lean/`. Two derivations from separate exports gave the same bytes.

## Added build and test expectations

| Gate | Component | Recorded separately as |
|---|---|---|
| A3 | five local rebuilds; paths, users, locales, time zones, umasks | A3-local. A3-cross-host waits for the VPS |
| A6 | arena set, upstream script | A6a |
| A6 | arena set, sealed harness | A6b |
| A6 | start tests | A6c |
| A6 | forms test | A6d |
| A6 | `planted.py` | A6e |
| A6 | generated byte layer (`bytes-layer.sh --check`) | A6f, needs the full build |

The test scripts are upstream's, run from a scratch clone at `519cff12`.
