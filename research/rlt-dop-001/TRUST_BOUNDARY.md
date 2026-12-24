# Trust boundary (preliminary)

Read at Doppio `519cff12`, con-leche `e3f386af`, Kraken `f354d1e3`. Preliminary means read by eye and by a lexical scan. Lean has confirmed nothing here yet; that is 001A and 001B.

## 1. What the theorem says

`Doppio.sound` has one hypothesis, `System.Platform.numBits = 64`, about the Lean that reads it. It concludes `Soundness binary digest`, which has three parts.

1. **Identity.** The SHA-256 of `binary`, a Lean value holding the file's bytes, is `digest`.
2. **A start exists.** For every command line without zero bytes inside arguments, and under 2³² arguments and bytes, some state satisfies `Entry`.
3. **Every run ends, and 0 has a meaning.** From every such state, each run reaches `exit_group`. If the low byte of the status is 0, then the process opened the FILE its command line names, read bytes `b` until `read` returned 0, and:
   - con-leche's parser reads `b` as declarations, and its plain checking function accepts them, prepared with con-leche's prelude, at its own pin list;
   - in every `SetTheory V`, some model satisfies every constant of those declarations;
   - no such constant has a type that is literally `False` or `Empty`.

## 2. What it guarantees, by result

| Result | Covered by the theorem | Left to other evidence |
|---|---|---|
| **Binary identity** | The Lean value has this SHA-256 | That the file you run has it (hash it), and that the digest names one file |
| **Execution behaviour** | Every modelled run ends; status 0 has the meaning above | That the processor and Linux match the model |
| **Declaration acceptance** | con-leche's plain function accepts all parsed declarations | That these are the declarations you wanted |
| **Mathematical soundness** | A model exists, given a set theory | That such a set theory exists |
| **Statement correspondence** | Outside the theorem | Human or registered review |

Outside the theorem as well:

- **Statuses 1, 2, 3 and 125.** The theorem gives them no meaning. A 1 is evidence of rejection by observation only. README records that very large numbers can also produce it.
- **Completeness.** No theorem says a correct file is accepted.
- **Time and memory.** Termination is proved without a bound. README reports small valid files with no answer when stopped.
- **Printed output.** `write` may return anything and leaves no record in the model.

## 3. Input completeness

The direct answer to the registered question. **Guaranteed:** on status 0, `b` is everything `read` delivered before it returned 0, and no part of `b` was skipped. A file too large for the reserved memory ends with 125.

**Left open:**

| Gap | Why | Handling |
|---|---|---|
| `b` equals the file on disk | The model has no file system; it defines the input as what `read` returned | Hash the file before and after; run without a tracer or an answering filter |
| The export is whole | A prefix ending at a record boundary is itself a valid export; an empty file parses to no declarations | Build a declaration roster independently and compare it with the exporter's intent |
| The target theorem is present | Doppio reports no names or counts | Require the target's name and statement in the roster |
| The file stands alone | Missing prelude records are supplied by con-leche, and the model then constrains only the file's own constants | Record which prelude records the file declares |
| `sorryAx` declarations | `constantsOf` leaves the axiom out; uses of it are refused | Report the presence of the record |
| Proof values | The model clause for a theorem constrains its type only; proofs are covered by con-leche's acceptance | Cite both conclusions together |

## 4. Dependencies of the proof

```
Doppio.sound
└─ Layer.soundness_of_own                      Doppio/Headline/FromStatement.lean
   ├─ binaryLayer                              the bytes, decoded, are the start code, six syscall routines and checker text
   ├─ binary_sha256                            SHA-256 evaluated in Lean's kernel
   ├─ version37_two_step_own                   cl_parse and cl_fold return; ACCEPT implies con-leche's plain acceptance
   │  └─ twoStep_top_of                        applied to three facts on tables and pins, and twoStepF2_A_closed_own
   └─ Layer.soundness_of                       Doppio/Headline/Proof.lean
      ├─ Layer.entry_exists                    part 2
      ├─ Layer.runs                            start code + placement + the two calls = every run of the file
      └─ Model.file_of_checkDeclsPure          con-leche acceptance implies a model and no False or Empty
```

Static import closures, from a script that follows `import` lines:

| Closure | Doppio modules | con-leche | Kraken | Lines |
|---|---:|---:|---:|---:|
| What the statement is read with | 15 (8 definitions, 7 data) | 78 | 15 | 35,811 |
| What the proof imports | 10,183 | 613 | 30 | 2,234,980 |

A lexical scan of the proof closure, comments and strings removed, found:

| Pattern | Hits | Reading |
|---|---:|---|
| `axiom` declarations, `sorry`, `native_decide`, `bv_decide`, options that skip the kernel | 0 | consistent with C-11 and C-12 |
| `opaque` | 4 | `natHash` in con-leche, `unresolvedLabel` in Kraken, two parser entry points in Kraken |
| `extern`, `implemented_by`, `unsafe` | 10 | con-leche's native hash and driver, Kraken's parser; they affect compiled code, which the kernel ignores |
| Mentions of `addDecl` in metaprograms | 26 | these add declarations by program; two files call `addDeclCore` directly, and that they keep the kernel check is to be confirmed in 001A |

The scan is a guide. It cannot see what macros generate, and one Kraken example outside the closure does contain `sorry`. The deciding evidence is Lean's `#print axioms` and an independent replay of the exported proof. In Phase 0 the statement files, the joining proofs in `Doppio/Headline/` and `Doppio/Model.lean`, and the two-call statement were read. The generated fields of `binaryLayer`, the start-code proof, and everything below `twoStepF2_A_closed_own` were scanned only.

## 5. Assumptions

| ID | Assumption | Where | Checked upstream by |
|---|---|---|---|
| T-01 | The processor executes instructions as Kraken says | Kraken `X64/Semantics` and imports | random tests of each form except `syscall` |
| T-02 | The decoder reads bytes as a processor does | `Doppio/Bytes/Decode.lean`, 377 lines | tests against GNU as |
| T-03 | A conditional jump behaves as written | one line in `Headline/Process.lean` | tests |
| T-04 | Instructions come from the file's bytes, never from altered memory | `File.fetch` | segments are mapped without write permission |
| T-05 | Linux answers six calls as the contract says | `Doppio/Start/Os.lean` | start tests |
| T-06 | Linux starts the process as described | `Entry`, `ArgsAt` | start tests |
| T-07 | Linux itself answers; no tracer or filter invents answers; nobody else writes the memory | prose only | cannot be stated in the model |
| T-08 | Page faults, signals and the alignment flag can stop a run, never create a 0 | prose only | argument in README |
| T-09 | `Sha256.lean` is SHA-256, and collisions are infeasible | `Doppio/Bytes/Sha256.lean` | five test vectors, evaluated by the kernel |
| T-10 | con-leche's parser gives an export its intended meaning | `Frontend/ExportC.lean` | con-leche's own proofs and tests |
| T-11 | `IsModel` and `constantsOf` mean what a reader expects | `ConLeche/IsModel.lean` | reading |
| T-12 | A `SetTheory` exists: ZF with an ω-chain of universes | `SetTheory/Core.lean` | cannot be proved in Lean; without it conclusions 2 and 3 are empty and conclusion 1 remains |
| T-13 | Lean's kernel and the three axioms are sound, and Lean's front end reads the statement as we do | Lean v4.37.0 | con-leche and Doppio on the export |
| T-14 | `leanexport` writes the theorem Lean proved | Lean v4.37.0 | con-leche's comparison step |

Kraken lets every value that the manuals leave undefined be arbitrary, and treats faults and unmapped accesses as having no successful step. Both choices make the theorem harder to prove, which favours the reader.

## 6. Independence of the checkers

| Pair | Shared | Weight of agreement |
|---|---|---|
| Doppio and con-leche | parser, checking function, pins, prelude, set model, much proof text | low for the specification, high for Lean's compiler and runtime |
| con-leche and Lean's kernel | Lean's compiler, runtime and big-number library | moderate |
| Nanoda and Lean's kernel | type theory; separate Rust code | higher |
| OxiLean and Lean's kernel | type theory; separate Rust code | higher |
| Doppio checking its own proof | the theorem under test | corroboration only |

## 7. Questions carried to 001B

1. Does `#print axioms` on both theorems match C-11, and does an independent replay agree?
2. Do `T-01` to `T-06` cover the features a modern kernel uses at process start, such as the vDSO, shadow stacks and huge-page advice?
3. Does a missing prelude record change what conclusion 2 means for that file?
4. Is C-17 derivable as a short theorem from the pinned con-leche?
5. Which Kraken changes between `5d7685b8` and `f354d1e3` touch instructions the binaries use?
