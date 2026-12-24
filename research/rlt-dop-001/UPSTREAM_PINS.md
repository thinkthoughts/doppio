# Upstream pins

Observed 2026-12-24 with `git ls-remote`, `git rev-parse` and `sha256sum`.

## 1. Repositories under study

| | Doppio | con-leche (pinned by Doppio) | con-leche (fork head) | Kraken |
|---|---|---|---|---|
| Upstream | `leanprover/doppio` | `leanprover/con-leche` | `leanprover/con-leche` | `AeneasVerif/kraken` |
| Commit | `519cff12133ef034313107a7b46c8822be52f905` | `e3f386afa3429c9cae6e8f1280710eb23a120683` | `441d63e48b1f2cca06757332e5c9b988435ba1bc` | `f354d1e3462ad3c6d4c8a66fa336ea7d6ed831e0` |
| Tree | `f13e20a028ed4a5a274c31f6bc99283b8f3a657c` | `3968e432ae430ff4b7be74f4b2e9ce988fbfecfd` | `a159dc759658c81c7bef6655cee35bb6bb3df369` | `e8b9073b7e946609876f63472fb0dfc604c179f8` |
| Committed | 2026-12-24 | 2026-12-16 | 2026-12-24 | 2026-12-22 |
| Licence | Apache-2.0 | Apache-2.0 | Apache-2.0 | MIT |
| Lean | v4.37.0 | v4.37.0 | v4.37.0 | v4.37.0 |

On the day of registration `thinkthoughts/doppio` `main` and `thinkthoughts/con-leche` `master` equal their upstream heads. The con-leche pin is an ancestor of the fork head, 33 commits back.

Doppio also credits text from con-ron `27711c4d` and con-agua `1dece27e` (Apache-2.0) and Batteries `b4b25a38` (Apache-2.0) in `THIRD-PARTY-NOTICES.md`. Their libraries are not build dependencies.

## 2. Doppio artifacts

| Artifact | SHA-256 | Bytes |
|---|---|---:|
| `checker/bin/doppio` | `ad803a392c206e5ace44983dac0fac5e2b6b59371b280e47b41e69c58fa17bfa` | 4,997,416 |
| `checker/asm/MANIFEST` (449 files) | `789c9efae30ba1b211caa55e0b8d0ba955e1072d420fd53867bacf7b7f96785b` | |
| `checker/start/_start.s` | `f1d48497a0b86a4a756eaea50d5a50ba74ede23ef28cc8d280780bc621032ddc` | |
| `checker/start/os.s` | `7ccfa2516ac4d6b3ccf889ba84d0fcb69390e08f837d4b60afe094e7197e3d69` | |
| `checker/start/link.ld` | `ccd981df7e306d925aa3be573390e5de7b03faaf3ff9c77460a1eaee17657c20` | |
| `checker/build-start.sh` | `dcbd6c9503e4c5319f68542e8acb0f514fc4b61e85f9e24d32ccb5a9291b802f` | |
| `checker/maker/mkbin.py` | `e27e013aabac6319d634ae2c827fc9da0463f636631a4dc3592020d91be71a28` | |
| `check.sh` | `19e7b017b486fcea0467d66195f3e64b0278217eb1ca09a7022aaa0cc8e41ac6` | |
| `check.conf` | `2b457bced02fcc0a5f4b446d35b6a7fa93c72f3ca84447b75bab89ab44377293` | |
| `lake-manifest.json` | `9dfa681b62b5f9fab3c508134f8be66e082a4bb478fa6e83727fa900e55880d4` | |

The binary's digest agrees in three places: the file, `check.conf`, and the literal in `Doppio/Headline.lean`. The MANIFEST digest agrees with the one in `ConLecheX86Text/Version37.lean`. Agreement of digests identifies files; it says nothing about the proof.

The binary is a static ELF-64 executable with entry `0x401000` and four loaded segments, none writable.

## 3. Binaries in the history

| Commit | Date | File | SHA-256 | Statement form |
|---|---|---|---|---|
| `9fcab762` | 12-17 | `leap` | `fe030af0083f6d4205c3f3a5124f11158bf523106a5505877bdbb45d1cde1b30` | earlier form |
| `24f237a3` | 12-18 | `leap` | `287a0f1d4ebb4363391d1501699422317b9c301a72bf23f06031b6fb4b1b4aa5` | earlier form |
| `a39cacc4` | 12-20 | `leap-asm` | `f00ffb0aad291c9fc285c9c23d96e3ff2b0d7ac0c708f8337fec8017f86976df` | earlier form |
| `c148bfbd` | 12-22 | `leap` | `18f8a0cae7351e74e5b6744ef0838cc3a66738dc7f16bde618618b8f7e639059` | `Soundness` |
| `a63db3fe` | 12-23 | `leap` | `d59751742680a103be11f3cf18caf96f8db45ac655ac9820aaff255b9615757d` | `Soundness` |
| `4e0ac760` | 12-23 | `doppio` | `4097a221cb1c196fa927dec6e09d260af736efa1080a9ab58b7b9bb9fb844dcb` | `Soundness` |
| `1ea299e7` | 12-23 | `doppio` | `f877a403dd1bca48a53d27ff31451cce9faed04693d6d81751a3b515693e5dcc` | `Soundness` |
| `50891161` | 12-23 | `doppio` | `df09bdbc53afcf2b879686e6062595da6fd3d7dbe3d4b8b674f1fc7f8c95506e` | `Soundness` |
| `1d6902e9` | 12-24 | `doppio` | `ad803a392c206e5ace44983dac0fac5e2b6b59371b280e47b41e69c58fa17bfa` | `Soundness` |

The first three used Lean v4.36.0 and con-leche `0cc8c865`. All later ones use Lean v4.37.0 and con-leche `e3f386af`.

## 4. Comparison engines

| Engine | Pin | Export formats | Identity status |
|---|---|---|---|
| Doppio | digest in §2 | 3.1.0, 3.2.0 (header version ignored, per README) | fixed |
| con-leche, theorem pin | `e3f386af…` | same parser as the theorem names | executable digest due in 001A |
| con-leche, fork head | `441d63e4…` | to be observed | executable digest due in 001C |
| Lean kernel, 3.1.0 track | v4.37.0, `8ace68f13a4e75a6379035dc8cb6366221ca8c1d`, `leanchecker --from-export` | its own toolchain's exports | executable digest due in 001A |
| Lean kernel, 3.2.0 track | v4.38.0-rc1, `4b0b4e960f459d46bcc702df65fcda065cba602f` | 3.2.0 | executable digest due in 001A |
| Nanoda | `7aa17cf6d5aca6a298db935f5a317076db2d1e25`, tree `cf94c44954e71bc4085c49337491d23f49513b08` | 3.1.0 up to, excluding, 3.2.0 (`src/parser.rs`) | as accepted in RLT-OXI-001 |
| OxiLean | `906967a92fe89636fbf6c03b4baba748c0d30345` (0.1.7) | header pin 3.1.0, Lean 4.37.0-rc1 | as accepted in RLT-OXI-001 |

The patched Nanoda candidate stays a sensitivity engine, as RLT-OXI-001 registered it.

## 5. Inputs

| Input | Identity | Status |
|---|---|---|
| Arena December 2026 archive | SHA-256 `9eed60df0425cd93b7b672c507441d21734119e40ea448f524046a93ad7354d2`, 8,788,554 bytes, 140 good and 98 bad files | digest confirmed against Doppio's CI file |
| Mathlib, published benchmark | mathlib4 `v4.38.0-rc1`, `59eeb892afd065d2c2235b764388c2ea2f47e00b`; module `Mathlib`; arena page lists 6.3 GB, 118.7 M lines, format 3.2.0 | recipe only: upstream publishes no digest of the export |
| Mathlib, five-engine track | mathlib4 `v4.37.0`, `b19a33db3379b26e9dd8e640ee93c4f0548fca0a` | proposed (D-3) |
| con-leche fixtures | `tests/e2e` at `e3f386af`; `e2e-expected.txt` SHA-256 `50293ad61adc004b83c2caf06ec6f126eda9ddc71951b4f23bc1ea5e30a1bb91` | selected files pinned in CONTROL_REGISTER |

Arena definitions were read at `leanprover/lean-kernel-arena` `4cdd4fc1392f392e7fa78857f8c945320adaf4dd`. Doppio is not among its checkers there or on the Mathlib page as read on 2026-12-24.

## 6. Build requirements

| Task | Needs |
|---|---|
| Rebuild the binary | Linux x86-64, Python 3, llvm-objdump, objcopy, **GNU as and ld 2.41**. Upstream says other versions may change the bytes. Ubuntu 22.04 ships 2.38 and 24.04 ships 2.42, so 2.41 must be built from source. |
| Replay the proof | elan, Lean v4.37.0 (661 MB download), git, Python 3, network on the first run |
| Upstream start tests | gcc, Python 3, con-leche's fixtures, permission to use ptrace and seccomp |
| Upstream forms test | llvm-objdump, GNU as, a built tree |

## 7. Resource estimates

"Published" figures are upstream's. "Planning" figures are ours and carry no measurement.

| Task | Published | Planning |
|---|---|---|
| Rebuild the binary | "a few seconds" | any small host |
| Arena set on Doppio | CI limit 10 min | any host with overcommit allowing a 42 GiB reservation |
| Lean build | 46 min and 62 GiB peak at 64 threads, for the smaller `a63db3fe` tree | about 49 core-hours or more; 8–16 threads; 64 GiB RAM |
| Export of both theorems | 11 min, 20 GiB, 9.0 GB file (`a63db3fe`) | similar or larger |
| con-leche on the export | 13 min, 31 GiB with 8 workers (`a63db3fe`) | fewer workers, less memory, longer |
| Doppio on the export | 5 min, 13.5 GiB, beside con-leche (`a63db3fe`) | runs with the row above, so 45 GiB together |
| Whole check | 84 min on 192 threads; CI allows 360 min with 8 threads | 4–8 h on 16 threads; 100 GB free disk |
| Mathlib on Doppio | 55.76 s, 10.65 GiB, 99,098,273,699 instructions on EPYC 9R14 | 16 GiB RAM |
| Making the Mathlib export | unpublished | 32 GiB RAM, 40 GB disk |

The current `VERIFY.md` gives only "tens of gigabytes" and "a long build". The precise figures above come from its revision at `a63db3fe` and describe an earlier binary.

The Phase 0 workspace has 2 cores, 7 GiB RAM and 61 GB free disk. It can rebuild the binary and run small inputs; it cannot replay the proof or check Mathlib.
