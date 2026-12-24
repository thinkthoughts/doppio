# Control register

Registered 2026-12-24, before any execution. Expected results are predictions from reading; a surprise is a finding.

**Hard** expectations follow from a theorem or from identity, and one violation stops the stage. **Soft** expectations are observations or predictions, and a deviation is recorded.

For Doppio this gives a useful asymmetry. If con-leche's plain function rejects or declines an input, then "Doppio never returns 0" is hard. (The codes below come from con-leche's compiled program, which runs a faster function. 001C confirms the plain function's answer before calling a violation.) "Doppio returns 0 on a correct file" is always soft, because completeness is unproved.

## 1. Fixtures from con-leche

Files in `tests/e2e/` at `e3f386af`, format 3.1.0. The con-leche column is upstream's expected exit code. A dash marks files without a version header.

### Positive

| ID | File | SHA-256 | con-leche | Doppio |
|---|---|---|---:|---|
| P01 | `indexed_vec.ndjson` | `486498e27b7d6f9c642d7e828a0500a903256ab928ebd63d1db1f6f9b383b24f` | 0 | 0, soft |
| P02 | `prop_proj.ndjson` | `5155d5837a517c6e2b696a0b246ea917098edbb7f5dc471eafe5ea1a8ab89f5f` | 0 | 0, soft |
| P03 | `nat_ops.ndjson` | `d92697d1ff644999af685470166e330eb31c11adcd2b9fa752e69d6a7b1ff603` | 0 | 0, soft |
| P04 | `std_axioms.ndjson` | `a9630f002c25eb6fb877eb8b162a1e59c0ce52d4f8b1e612c7f58b024aa09cf8` | 0 | 0, soft |
| P05 | `sorry_unused.ndjson` | `3c27231ea648234412e143e172578031318754150ffa357736b280d64fe7753b` | 0 | 0, soft |
| P06 | `final_line_no_newline.ndjson` | `906d31d28dfabac92f25150a5fe58dbe62c95b0816285feb6a5ba11708034b86` | 0 | 0, soft |

### Negative

| ID | File | SHA-256 | con-leche | Doppio |
|---|---|---|---:|---|
| N01 | `zero_ctor_false_proof.ndjson` | `26ccb9b527fb0bbc909b7a16abc43be0f367ff8f8a52ca1fdc459fc65eeb438a` | 1 | never 0, hard; 1, soft |
| N02 | `false_redefined.ndjson` | `3ec5d8263aaf8b9ecdfd0d3786e7d6a0bd7c458a1fa10e8f8880d9cc050cca61` | 1 | same |
| N03 | `false_rec_bad.ndjson` | `c829692b72c68227e68a52e043625637b0359df2c1dfe0e5f0a136a7b384f99c` | 1 | same |
| N04 | `empty_redefined.ndjson` | `68bce29f313a3e01e33bc66f5148d5425b93c25f6bf931a2cc43cd67692c9fe0` | 1 | same |
| N05 | `basis_nat_rule_bad.ndjson` | `59464e558856719877334612a110fba6250fc4b450546e6bc22b6cb1cccf9c49` | 1 | same |
| N06 | `basis_quot_lift_type_bad.ndjson` | `13e52385cfef888a0ed44d3f5def65a83f24728f027a855321d8ab5e28b241e8` | 1 | same |
| N07 | `prelude_bool_redefined.ndjson` | `b09af1b5313651f9d754bf5e284d5c3f07bb9967c1b08c0b818bd5e7fd55da1d` | 1 | same |
| N08 | `yolo_decline_vs_accept.ndjson` | `460cdb6e3b0214b27a59581374a1ef4a20b69891f7c628892ffa472290a1c371` | 1 | same |
| N09 | `blank_line_mid.ndjson` | `8c12de616321bab4b0720204cb6c397a1de71023275c0a7d7fa792a20da56025` | 1 | same |
| N10 | `meta_line_absent.ndjson` (–) | `bbd0e54a41e5abe5077ac8e56297e15dd71236db585b33b531e165a0d9cb5439` | 1 | same |
| N11 | `meta_line_late.ndjson` | `83f5dfbd0adcff578b020aedb2c0937ef53c72f5fdb57ded87017b5021935a6b` | 1 | same |

N09–N11 test the file format. Other engines may read these files more leniently, and such differences are parser findings.

### Unsupported

| ID | File | SHA-256 | con-leche | Doppio |
|---|---|---|---:|---|
| U01 | `sorry_use.ndjson` | `0e5a869c9ba74c6dd9863beca478a354933e9b99b4dec5accf40fe50b45fa18f` | 2 | never 0, hard; 2, soft |
| U02 | `sorry_use_midstream.ndjson` | `0b7c2c28dbfebaf1a8e1225f6646334370885298f1f0876eba7adb11e42ddff4` | 2 | same |
| U03 | `custom_axiom_declined.ndjson` | `d1b7b0d6399161372e820697c0ea94127179ae4eaea59bd05676702e393c2808` | 2 | same |
| U04 | `native_decide_axiom.ndjson` | `fe04f48eb41fcebbedfc859be4eb9a0bcf98d6b6884d1003c04eed9cc93faec5` | 2 | same |
| U05 | `ind_unsafe.ndjson` | `d6a9713140258cff32bfdb14f368dd8ea13cbd45dc96b7848f3f06f9e7cddafa` | 2 | same |
| U06 | a format 3.2.0 export of `Init.Prelude`, Lean 4.38.0-rc1 | fix before 001C | 0, soft | 0, soft; Nanoda UNSUPPORTED, soft |

Lean, Nanoda and OxiLean may accept U01–U05, because their axiom policies differ. Each engine's axiom policy is recorded with its result, and such a difference is reported as policy rather than disagreement.

### Arena set

| ID | Input | Expected |
|---|---|---|
| R01 | 140 good files | 135 exit 0; the 5 named declines exit 2; soft |
| R02 | 98 bad files | no exit 0; 95 exit 1; the 3 named declines exit 2; soft |

R02 is soft because the arena decides "bad" by its own standard. Any exit 0 still triggers a review.

## 2. Input completeness

Derived files are built by a script committed before use, and their digests are added by amendment.

| ID | Input | Doppio exit | Outcome after admission |
|---|---|---|---|
| I01 | Empty file, SHA-256 `e3b0c442…52b855` | 0, soft | INCONCLUSIVE: empty roster |
| I02 | Header line only | 0, soft | INCONCLUSIVE: empty roster |
| I03 | A valid export cut at a record boundary before its target | 0, soft | INCONCLUSIVE: target missing |
| I04 | The same export cut inside a record | never 0, hard | FAIL, soft |
| I05 | `leanexport` with a misspelt theorem name | 0, soft | INCONCLUSIVE: target missing |
| I06 | A valid export without its `Bool` record | 0, soft | PASS with synthesized prelude noted; other engines likely refuse |
| I07 | FILE replaced during the run | any | INCONCLUSIVE unless both input digests match |
| I08 | FILE is a pipe, bytes copied aside | same as the ordinary file, soft | judged on the copied bytes |
| I09 | A filter answers the first `read` with 0 | 0, soft | INCONCLUSIVE: outside the contract (T-07) |
| I10 | Target name kept, statement weakened to `True` | 0, soft | kernel PASS with correspondence UNFAITHFUL |

I10 is the control for the rule that acceptance and correspondence differ. I09 repeats an upstream test and runs only in an isolated environment.

## 3. Verdict handling

These test our harness, using stub programs in place of a checker. All are hard.

| ID | Situation | Required outcome |
|---|---|---|
| V01 | Unpinned program prints `verdict 0`, exits 0 | INCONCLUSIVE |
| V02 | Pinned identity expected, one byte of the file flipped | refused before execution |
| V03 | Prints `verdict 0`, exits 1 | FAIL, with the mismatch noted |
| V04 | Exits 0 without printing | judged on status and admission; the mismatch is noted |
| V05 | Killed by a signal | INCONCLUSIVE |
| V06 | Runs past the limit | TIMEOUT |
| V07 | Real Doppio under a 4096 MiB address-space cap | INCONCLUSIVE; native status 125, soft |
| V08 | Checker exits 1 inside a pipeline whose last command exits 0 | FAIL |
| V09 | con-leche stub accepts, count one below the roster | INCONCLUSIVE |

## 4. Build and proof

| ID | Situation | Expected | Type |
|---|---|---|---|
| B01 | Hash of the committed binary | equals the pin | hard, confirmed in Phase 0 |
| B02 | Rebuild with binutils 2.41 | identical bytes | soft: upstream's observation |
| B03 | Rebuild with another binutils version | recorded either way | information |
| B04 | One assembly file altered in a scratch copy | build script refuses by MANIFEST | soft |
| B05 | `check.sh` with a wrong digest in a scratch `check.conf` | FAILED at step 1 | soft |
| B06 | `planted.py` | "n of n as required" | soft |
| B07 | Comparison step given a statement for another digest | not justified | soft |

B04, B05 and B07 alter scratch copies only.

## 5. Optimization

| ID | Comparison | Expected |
|---|---|---|
| O01 | The same positive, negative and unsupported controls on `18f8a0ca`, `d5975174`, `4097a221`, `ad803a39` | never 0 on N and U, hard, once each binary's own proof is replayed; otherwise soft |
| O02 | The same Mathlib export on the same four | instructions fall at each stage, soft |
| O03 | Two copies of one binary under different labels | no difference beyond noise; this calibrates the measurement |
| O04 | Decoders of successive stages on the earlier binary's code | the same instructions, soft |

## 6. Freeze procedure

Before each stage: commit the scripts that derive inputs, add the digests of all derived files, and record the reviewer's approval of the amended register. Results are written only after that commit.
