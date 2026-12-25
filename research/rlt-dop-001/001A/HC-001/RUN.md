# HC-001: independent acceptance run

For an independent operator, as an ordinary user, on the Ubuntu 22.04 VPS. `COMMIT` is the commit under review, given in full in the developer report's hand-over message. **Stop point: the operator returns the evidence. Acceptance is the reviewer's decision.**

## Commands

```bash
git clone --branch rlt-dop-001a-hc1 https://github.com/thinkthoughts/doppio rlt-dop-hc1
cd rlt-dop-hc1 && git checkout --detach COMMIT && git rev-parse HEAD
sudo sysctl vm.mmap_rnd_bits          # a reading; 32 on this VPS on 2026-12-24

S=research/rlt-dop-001/001A/HC-001/vps/hc_accept.sh
bash $S --work ~/hc-001 --reuse <EARLIER> --bits 32 --preflight
bash $S --work ~/hc-001 --reuse <EARLIER> --bits 32 ; echo "exit $?"
```

`<EARLIER>` is the work folder of the finished 001A2 run: the folder that holds `binutils`, `lean`, `doppio` and `rlt-dop-001a-evidence.tar.gz`. If it is gone, leave `--reuse` out. The script then downloads and builds everything itself.

## Resources

| | With `--reuse` | Without |
|---|---|---|
| Free disk beyond the reserve | 6 GiB (4.9 used in our test) | 14 GiB (11 used) |
| Reserve kept free | 20 GiB, changed with `--reserve-gib N` | the same |
| Available memory | 7 GiB: con-leche takes 5.7 GiB on one input. Run nothing heavy beside it. | the same |
| Download | none, if the earlier downloads are there | about 700 MB |
| Time on 2 threads | 20 minutes | 26 minutes, plus download time |

Packages: git curl python3 gcc g++ make tar xz-utils zstd patch binutils llvm. The script names what is missing and stops.

It needs no root, changes no setting, and writes only into its new work folder.

## Expected outcome

Exit **0**, and these lines:

| Step | Expected |
|---|---|
| `con-leche-identity`, `corpus`, `deterministic`, `upstream-unchanged`, `corrections-apply` | OK |
| `results` | OK: BUILD PASS, IDENTITY PASS, **PROOF INCONCLUSIVE, CORRESPONDENCE INCONCLUSIVE**, AGREEMENT PASS; the harness itself exits 3 |
| `arena/accept` | 140 of 140: 135 accepted by both, 5 declined by both |
| `arena/refuse` | 98 of 98: 95 rejected by both, 3 declined by both |
| `frozen` | 13 of 13 and 18 of 18 |
| `mut/refuse`, `mut/unspecified` | 21 of 21, 9 of 9 |
| `selftest` | 54 of 54 |
| `corrections` at 32 bits | 13 ok, 0 deviations, 1 not run (C13-3 needs 28 bits) |
| last lines | `hc_accept: AS REGISTERED`, then two digests |

`C13-1` runs upstream's *uncorrected* test and expects it to fail at least once in three runs. By the measured rates that happens in more than 99 of 100 cases.

Return `~/hc-001/hc-001-evidence.tar.gz` and the two printed digests, taken before anyone reviews them.

## How to read a deviation

| Seen | Meaning |
|---|---|
| `HARNESS_FAILURE` on a row | The run gave no verdict: memory, time, or a wrong file. It says nothing about either checker. Send it all the same; do not repeat it silently. |
| `DISAGREE_REJECT` | Doppio rejected what con-leche accepted: a genuine disagreement |
| `SOUNDNESS_ALARM` | Doppio accepted what con-leche refused. Stop, keep everything, and tell the reviewer privately first. |
| BUILD PASS with IDENTITY FAIL | It compiled to other bytes. Send `five/build.json`, which records tools and libraries. |

## Adding the proof later

After the larger-host replay of [RUNBOOK.md](../replay/RUNBOOK.md), its final archive completes the other two categories:

```bash
python3 research/rlt-dop-001/001A/HC-001/harness/dopv.py assess --evidence ~/hc-001/five \
  --replay-archive replay-NN-final.tar.gz --replay-sha <its SHA-256>
```

Exit 0 needs all five. It is still a study result: `rlt_rv_admitted` stays false.
