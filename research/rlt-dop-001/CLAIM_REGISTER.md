# Claim register

Each row is a claim made upstream, recorded before testing. AI agents wrote much of the upstream text, so all of it is treated as claims.

**Phase 0 status:** `CLAIMED` = recorded only. `READ` = the cited source says this. `HASHED` = confirmed by digest or byte comparison. No row is verified by execution or by a kernel yet.

**Kind:** *formal* = Lean is said to prove it. *empirical* = observed by upstream. *assumption* = upstream says it is trusted.

## Identity and build

| ID | Claim | Source | Kind | Status | Stage |
|---|---|---|---|---|---|
| C-01 | `checker/bin/doppio` has the SHA-256 in the theorem | README, `check.conf`, `Headline.lean` | formal + identity | HASHED for the file; the Lean computation is CLAIMED | A |
| C-02 | The binary can be rebuilt byte for byte with `as` and `ld` 2.41 | VERIFY "The binary" | empirical | CLAIMED | A |
| C-03 | It is assembly only, with no compiler in between | README | empirical | READ: the build script refuses a build that called a C compiler | A |
| C-04 | Kraken is fetched unchanged at the pinned commit | README | identity | HASHED: the former vendored copy equals `f354d1e3` | A |

## Theorem and proof

| ID | Claim | Source | Kind | Status | Stage |
|---|---|---|---|---|---|
| C-10 | `Doppio.sound : numBits = 64 → Soundness binary 0xad80…7bfa` | `Headline.lean` | formal | READ | A |
| C-11 | It uses only `propext`, `Quot.sound`, `Classical.choice` | README | formal | CLAIMED; the static scan agrees | A, B |
| C-12 | No proof has a hole | PROOFS | formal | CLAIMED; the static scan finds none in the theorem's import closure | A |
| C-13 | Every run ends, as long as Linux answers and nothing stops the process | README | formal | READ in `Soundness` part 3 | B |
| C-14 | Status 0 implies con-leche's plain function accepts the bytes read | README line 1 | formal | READ | B |
| C-15 | Status 0 implies the declarations have a model in every set theory | README line 2 | formal | READ | B |
| C-16 | Status 0 implies no constant has type `False` or `Empty` | README line 3 | formal | READ; the test is on the type's syntax | B |
| C-17 | A file that uses `sorry` or a non-Lean axiom is never accepted; this follows from line 1 | README | formal by inference | READ in con-leche's `checkDeclKind`; no separate theorem in this repository states it | B, C |
| C-18 | `Doppio.safe`: the process writes only its own memory and reads only its memory, its image and its command line | `Safety.lean` | formal | READ | A, B |
| C-19 | con-leche and Doppio accept the export of the proof | VERIFY | empirical | CLAIMED | A |
| C-20 | A start state exists for every admissible command line, so the statement is not vacuous on that side | README | formal | READ in part 2 of `Soundness` | B |

## Behaviour and tests

| ID | Claim | Source | Kind | Status | Stage |
|---|---|---|---|---|---|
| C-30 | Every instruction form except `syscall` matched a real processor | `checker/forms/README.md` | empirical | CLAIMED | A |
| C-31 | Linux behaved as the contract says in thousands of runs | `checker/start-tests/README.md` | empirical | CLAIMED | A |
| C-32 | On the arena set Doppio gives no wrong answer; 8 named files are declined | README, `check-arena.py` | empirical | CLAIMED. The CI file implies 135 accepted, 95 rejected, 8 declined | A |
| C-33 | Nearly every correct file gets a yes | README | empirical | CLAIMED | C |
| C-34 | No known file is accepted by con-leche and rejected by Doppio | README | empirical | CLAIMED | C |
| C-35 | `check.sh` detects planted defects, all cases as required | VERIFY | empirical | CLAIMED | A |
| C-36 | An empty input is accepted | README | empirical | READ | A, B |
| C-37 | No value of `--work-gib` makes a yes wrong | README | formal by inference | READ: the theorem covers every command line | B |

## Performance

| ID | Claim | Source | Kind | Status | Stage |
|---|---|---|---|---|---|
| C-40 | Mathlib 4.38.0-rc1 accepted: 99,098,273,699 instructions, 55.76 s, 10.65 GiB | README at `83734e6c` | empirical | CLAIMED; one run, one vCPU, warm cache | A |
| C-41 | About 2.5 min and 13.1 GiB on Mathlib | README at `b0eb2408`, binary `18f8a0ca` | empirical | CLAIMED; the Mathlib revision is unstated | D |
| C-42 | About 85 s and 10.9 GiB on Mathlib | README at `a63db3fe`, binary `d5975174` | empirical | CLAIMED; arena `0fdb04b7`, which pins the same Mathlib commit as C-40 | D |
| C-43 | Binaries `4097a221`, `f877a403`, `df09bdbc` and `ad803a39` are each "faster" | commit messages | empirical | CLAIMED; no figures given for the first three | D |
| C-44 | `Doppio.sound` is proved for each binary and says the same | commit messages | formal | HASHED for the statement's text; see F-01 for the files under it | D |

## con-leche

| ID | Claim | Source | Kind | Status | Stage |
|---|---|---|---|---|---|
| C-50 | An accepted lean4export file has a model in every set theory (`main_json_model`) | README, `formalization.yaml` | formal | READ | B |
| C-51 | No accepted file declares a theorem of type `False` (`main_no_False`) | README | formal | READ | B |
| C-52 | Its guarantee leaves out Lean's compiler and runtime | README | assumption | READ | B |
| C-53 | The needed set theory follows from ω-many inaccessible cardinals | README, `bridge/` | formal | READ; separate Mathlib-dependent package | B |
