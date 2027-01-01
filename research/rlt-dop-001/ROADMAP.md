# RLT-DOP-001 — Independent Verification of Verified Optimization

**Status:** Phase 0 registered 2026-12-24, awaiting independent review. Stages 001A–001F have not started.
**Investigator:** Dan Hawkley (thinkthoughts), for the Reading Level Test (RLT) programme. Phase 0 was drafted by Claude (Anthropic); every statement here is open to the reviewer's check against the cited files.
**Branch:** `rlt-dop-001` of `thinkthoughts/doppio`, from upstream `519cff12`. All additions live under `research/rlt-dop-001/`.

## Question

Doppio is an x86-64 program, written by AI agents, that checks Lean proofs and carries a Lean theorem about its own bytes. Its authors replaced the binary several times for speed and re-proved the theorem each time. This study asks:

1. Can an independent party reproduce the binary, the proof and the published results?
2. What exactly does the theorem guarantee, and what does it rest on?
3. Did the guarantee stay equivalent while the program became faster?
4. Can Doppio and con-leche serve as RLT verification backends, and on what terms?

## Phase 0 in brief

Phase 0 was reading, hashing and static scanning. The checker was not run, no Lean file was elaborated, and no upstream test was executed. The archived arena test set was downloaded, hashed, counted and discarded.

| Document | Holds |
|---|---|
| [UPSTREAM_PINS.md](UPSTREAM_PINS.md) | commits, trees, digests, licences, toolchains, resource estimates |
| [CLAIM_REGISTER.md](CLAIM_REGISTER.md) | what upstream claims, where, and which stage tests it |
| [TRUST_BOUNDARY.md](TRUST_BOUNDARY.md) | what `Doppio.sound` says, its dependencies, its assumptions |
| [ACCEPTANCE_CRITERIA.md](ACCEPTANCE_CRITERIA.md) | what each stage must show, and the outcome vocabulary |
| [CONTROL_REGISTER.md](CONTROL_REGISTER.md) | controls and expected results, fixed before execution |

## Phase 0 findings

These come from reading and hashing. None is security-sensitive.

| ID | Finding | Consequence |
|---|---|---|
| F-01 | Apart from the rename from Leap, the words of `Soundness` are identical for all six binaries from `c148bfbd` on, while trusted files under them changed: the decoder gained instructions at `a63db3fe` and `4e0ac760`, and Kraken moved from `5d7685b8` to `f354d1e3` at `a63db3fe`. | "What the theorem says is unchanged" holds for the text. Equivalence of meaning needs its own argument in 001D. |
| F-02 | `release-20261224` is a branch, so it can move. `main` is two commits later with the same binary and the same Lean sources, and now fetches Kraken instead of vendoring it. The vendored copy equals upstream `f354d1e3` file for file, and its combined hash equals the one in the old `check.conf`. | Pin commits, never the branch name. |
| F-03 | Status 0 speaks of the bytes `read` delivered. An empty file is accepted by upstream's own account, and the parser accepts any prefix that ends at a record boundary. Doppio prints `verdict 0` and no declaration count. | Completeness of the input must be established outside Doppio. |
| F-04 | The theorem concerns the exit status. The model lets `write` return anything and records no output. | The line `verdict 0` is a diagnostic; the wait status is the evidence. |
| F-05 | Doppio reserves about 2×N GiB of address space, N = 21 by default and at least 14 to work. RLT-RV's accepted comparisons cap address space at 4096 MiB. | Under the current RLT-RV cap every run should end with 125. A resident-memory limit is needed. |
| F-06 | RLT-RV's outcome specification 1.0.0 says a process exit is never evidence of PASS. Doppio's only native evidence is its exit status, and that is what the theorem is about. | An adapter needs a registered admission rule. See decision D-2. |
| F-07 | Export formats split. The published Mathlib run uses Lean 4.38.0-rc1 and format 3.2.0. The pinned Nanoda refuses 3.2.0, and OxiLean's pinned header is 3.1.0. | A five-engine comparison needs a 3.1.0 corpus. |
| F-08 | The con-leche fork is 33 commits past the commit Doppio pins. `IsModel`, `SetTheory/Core`, `ExportC` and `CheckDecl` are byte-identical; `natOpPinSets` gained one entry. | Use `e3f386af` for anything tied to the theorem. Treat the fork head as a separate engine. |
| F-09 | Doppio was called Leap until 2026-12-23. The Lean Kernel Arena lists an unrelated `leap-kernel` (zksecurity/leap). Lean's toolchain also ships its own `con-leche`. | Identify every engine by digest and path. |
| F-10 | con-leche supplies the parser, checking function and model that Doppio's theorem names, and its program is also upstream's second checker of the proof. | Agreement between the two shares a specification. Lean's kernel, Nanoda and OxiLean are the less related voices. |
| F-11 | Some upstream checks are private: the `gate/` folder, the layout table, and the programs behind `tools/readme/SENTENCES.md`. | They stay CLAIMED, outside reproduction. |
| F-12 | When a file lacks con-leche's prelude records (`Eq`, `Nat`, `Bool`, `Empty`, `False`), con-leche supplies its own before checking. | An accepted file may be incomplete, and other engines may refuse it. |

## Stages

Each stage starts only after the previous one is accepted.

| Stage | Work | Gate |
|---|---|---|
| **001A** Baseline | Rebuild the binary with binutils 2.41, repeatedly and in different environments. Replay `Doppio.sound` and `Doppio.safe`. Run upstream's tests. Attempt the Mathlib run within the resource limits. | A-gates |
| **001B** Correspondence | Audit the theorem against the eight definition files its statement is read with. Inventory axioms and machine assumptions with Lean itself. Settle what is guaranteed about input completeness. | B-gates |
| **001C** Comparison | Run Doppio, con-leche, Lean, Nanoda and OxiLean on identical bytes, with positive, negative and unsupported controls. | C-gates |
| **001D** Optimization | Reproduce selected before-and-after measurements on one machine and one input. Test equivalence of the guarantees, trusted files included. | D-gates |
| **001E** RLT integration | Evaluate adapters for the SDK and RLT-RV, and replay accepted RLT exports. | E-gates |
| **001F** Reciprocal verification | Independent non-root VPS acceptance, sealed evidence, author-facing report. | F-gates |

## Decisions for the reviewer

| ID | Question | Proposed answer |
|---|---|---|
| D-1 | Where does the proof replay run? | A temporary machine with at least 64 GiB RAM and 100 GB free disk. The other parts of 001A fit a smaller host. |
| D-2 | How may status 0 count as PASS? | Under the admission rule in ACCEPTANCE_CRITERIA §3, registered as an RLT-RV amendment before 001E. Until then, record it as study evidence only. |
| D-3 | Which corpus carries the five-engine comparison? | Lean 4.37.0 exports, expected to be format 3.1.0 (confirm in 001A). The 4.38.0-rc1 Mathlib run stays a separate Doppio, con-leche and Lean track. |
| D-4 | Which optimization stages are measured? | `c148bfbd` → `a63db3fe` → `4e0ac760` → `1d6902e9`: first, two trusted-file changes, last. |

## Standing rules

- Upstream implementation, both fork `main` branches and the con-leche `master` branch stay unchanged.
- Controls and criteria are fixed before execution. Later changes are dated amendments beside the original text.
- Failed attempts and their logs are kept.
- Four results stay separate: binary identity, execution behaviour, declaration acceptance, mathematical soundness. Statement-to-source correspondence is a fifth, and no kernel supplies it.
- AI-written descriptions, upstream's and ours, are claims until checked.
- A possibly security-sensitive finding goes privately to the maintainers first and appears here only as "withheld, reported".

## Progress record

Added after registration. The text above is as registered at `e56b228b`; [REVIEW-ADDENDUM-001.md](REVIEW-ADDENDUM-001.md) governs where they differ.

| Date | Stage | State |
|---|---|---|
| 2026-12-24 | Phase 0 | Reviewed, with five conditions |
| 2026-12-24 | 001A1 small host | Done by the developer, `0e8c21d1` |
| 2026-12-24 | 001A2 VPS replay | Complete, with two deviations. Both archives verified and [reconciled](001A/reconciliation/RECONCILIATION.md). |
| 2026-12-24 | 001A3 larger host | [Plan](001A/replay/REPLAY-PLAN.md) and [runbook](001A/replay/RUNBOOK.md) final for review, with a 12-hour window and a €40 ceiling; nothing provisioned |
| 2026-12-24 | Upstream issues | Posted by the reviewer: [#2](https://github.com/leanprover/doppio/issues/2) for DOP-F13, [#3](https://github.com/leanprover/doppio/issues/3) for DOP-F14 |
| 2026-12-24 | 001A-HC-001 harness corrections | [Developer candidate](001A/HC-001/REPORT.md), stopped at its independent acceptance gate |
| 2026-12-31 | 001A-HC-001 amendment 002 | [Developer candidate](001A/HC-001/amendment-002/REPORT.md) for the reading of proof archives, stopped at its independent acceptance gate. HC-001, A6d and A6f await the VPS. |
| | 001A acceptance | **Open:** A4, A6d at 100 cases and A6f required and outstanding. A6c accepted by [exception RX-001](001A/REVIEWER-DECISIONS-001.md) |
| | 001B–001F | Not started |

New findings: [DOP-F13 and DOP-F14](001A/reconciliation/FINDINGS.md). Proposed RLT-RV requirements: [three](001A/reconciliation/RLT-RV-PROPOSALS.md).
