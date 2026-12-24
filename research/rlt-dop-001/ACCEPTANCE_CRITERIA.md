# Acceptance criteria

Registered before execution. A change is a dated amendment that leaves this text in place.

## 1. Outcomes

| Outcome | Meaning in this study |
|---|---|
| **PASS** | The engine accepted, and every admission condition in §3 holds |
| **FAIL** | The engine explicitly rejected the input |
| **UNSUPPORTED** | The engine explicitly declined, or its registered format range excludes the input |
| **TIMEOUT** | The registered wall-clock limit was reached |
| **INCONCLUSIVE** | Anything else: a full table, a crash, a signal, a usage error, missing or inconsistent evidence |

FAIL concerns the proof as supplied and leaves the truth of the theorem open. Every record keeps the native status beside the outcome.

## 2. Native results

| Engine | PASS candidate | FAIL | UNSUPPORTED | INCONCLUSIVE |
|---|---|---|---|---|
| Doppio | exit 0 | exit 1 | exit 2 | exit 3, 125, signal, other |
| con-leche `--verified` | exit 0 and accepted count equals the roster count | exit 1 | exit 2 | exit 3, signal, count mismatch |
| Lean `leanchecker --from-export` | exit 0 | exit 1 with a kernel message | export of another toolchain | other |
| Nanoda, RLT per-declaration harness | every roster member reported verified | explicit rejection | format outside its range | missing member, crash |
| OxiLean, RLT adapter | every roster member reported verified | explicit rejection | reported unsupported | missing evidence, crash |

RLT-RV's specification 1.0.0 (`dc77329d…05ec0c`) also defines ERROR and NOT_RUN and has no declaration-level INCONCLUSIVE. Records therefore carry both vocabularies:

| Doppio status | This study | RLT-RV 1.0.0 cell |
|---|---|---|
| 3 | INCONCLUSIVE | UNSUPPORTED, resource limit |
| 125, signal | INCONCLUSIVE | ERROR |
| never started | INCONCLUSIVE, noted as not run | NOT_RUN |

## 3. Admission rule for PASS

A completed process is a candidate only. PASS requires all of these:

1. **Executable:** SHA-256 equals the pin, taken before and after the run.
2. **Input:** SHA-256 equals the registered value before and after the run.
3. **Status:** taken from the operating system's wait result for that process, with no shell pipeline between.
4. **Environment:** no tracer, and no filter that answers calls in Linux's place. Filters that only refuse are allowed and recorded.
5. **Roster:** a separate parser lists the declarations. The list is non-empty and holds every registered target.
6. **Consistency:** any count or name the engine reports agrees with the roster.
7. **Limits:** time, memory and address-space limits are recorded and were not reached.

A PASS for Doppio is a whole-file result. It extends to each rostered declaration because its theorem says the whole list is accepted. A FAIL extends to no particular declaration.

## 4. Stage gates

### 001A — Baseline

| Gate | Requirement |
|---|---|
| A1 | The committed binary's digest equals the pin, `check.conf` and the theorem's literal |
| A2 | With binutils 2.41, the rebuilt file is byte-identical to the committed one |
| A3 | Determinism: at least 5 rebuilds across 2 paths, 2 users, 2 locales and 2 hosts give one digest. A build with another binutils version is recorded as information |
| A4 | `check.sh`, from a fresh clone, ends with `CHECKED` and exit 0, with the printed statement equal to C-10 and three axioms. `NOT CONFIRMED` is INCONCLUSIVE |
| A5 | `leanchecker` accepts the same export (`--lean-kernel`) |
| A6 | Upstream tests: arena set, `planted.py`, forms, start tests. Every deviation is listed |
| A7 | Mathlib: PASS under §3 with the export's digest, format and roster recorded. Lack of resources is recorded as not run |

001A is accepted when A1, A2, A4 and A6 hold. A3, A5 and A7 may stay open if the reason is recorded.

### 001B — Correspondence

| Gate | Requirement |
|---|---|
| B1 | Each of the eight definition files in `statement-reads` has a written reading by someone who did not write it |
| B2 | Axioms confirmed by Lean and by an independent reading of the export |
| B3 | T-01 to T-14 each marked confirmed, revised or open, with evidence |
| B4 | The input-completeness table is confirmed by controls I01–I09 |
| B5 | Each formal claim C-10 to C-20 maps to an exact part of the statement or is marked as inference |

### 001C — Comparison

| Gate | Requirement |
|---|---|
| C1 | All engines receive identical bytes; digests recorded per run |
| C2 | Every registered control is run on every applicable engine and reported, including unexpected results |
| C3 | No hard expectation is violated. One violation stops the stage and opens an investigation |
| C4 | Disagreements are quoted with native messages and never resolved by majority |
| C5 | Negative controls use one con-leche worker, since upstream warns that more may run on without an answer |

### 001D — Verified optimization

| Gate | Requirement |
|---|---|
| D1 | At least three binaries measured on one host, one input digest and one configuration |
| D2 | At least 5 runs each, order randomized; median and range of instructions, time and resident memory |
| D3 | For each stage, a table of every trusted file with its change classed as identical, comment only, extension or semantic |
| D4 | Equivalence of guarantees is claimed only where D3 supports it. An extended decoder needs evidence that earlier readings are preserved |
| D5 | Speed is reported as measured, and never as proved |

### 001E — RLT integration

| Gate | Requirement |
|---|---|
| E1 | The §3 rule is registered in RLT-RV before any adapter produces a PASS |
| E2 | Memory policy uses a resident-memory limit and leaves room for the address-space reservation |
| E3 | The 15 frozen exports of RLT-OXI-001 O2 are replayed; accepted evidence stays unchanged |
| E4 | The verdict-handling controls V01–V09 all fail closed |
| E5 | Doppio and con-leche are recorded as related engines, never counted as two independent votes |

### 001F — Reciprocal verification

| Gate | Requirement |
|---|---|
| F1 | A non-root operator reproduces the registered commands from a fresh checkout |
| F2 | Evidence is a manifest of SHA-256 digests, sealed before review |
| F3 | The report separates reproduced claims, findings, limitations and open questions |
| F4 | Reproduction, reviewer challenge and final acceptance are three separate decisions |

## 5. Stop conditions

Stop and report before continuing if a hard expectation is violated, a pin no longer resolves, a digest changes during a run, an upstream file needs changing, or a finding may be security-sensitive.
