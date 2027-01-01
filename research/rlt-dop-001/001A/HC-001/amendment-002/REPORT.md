# HC-001 amendment 002: developer report

**2026-12-31. Developer candidate, stopped at its own independent acceptance gate.** Registered and sealed at `7fb459f1`, implemented at `55c7925c`. Claude wrote both, so this is no independent acceptance. 001A is **not accepted**.

## Result

| Criterion | Result | Record |
|---|---|---|
| HC-A6 controls | The 21 new controls: as registered. The 32 S-controls and the 54 earlier harness controls: as registered, with P16 INCONCLUSIVE. Correction controls: 14 of 14 across both settings. | `evidence/full-run/`, `evidence/c13-*` |
| HC-A7 isolation | In each negative control of the amendment exactly one check fires, the registered one | `evidence/full-run/proof-controls.jsonl` |
| HC-A7 mutation | 67 of 67 mutants killed: every check switched off, and every part of a joined condition. No survivor. | `evidence/full-run/mutants.jsonl` |
| HC-A8 | Runs `full` and `reuse` of 2026-12-24: same five results, rows and exit | |
| HC-A9 | The rehearsal stays INCONCLUSIVE. The fifteen original archives: no PASS in either mode. | `evidence/original-probes-against-new-reader.txt` |
| HC-A10 | Files sealed earlier are unchanged | `MANIFEST.sha256` |

The run started from a clean clone, as an ordinary user, with Python 3.10 and everything built anew. Its five results are those of a small host: BUILD, IDENTITY and AGREEMENT PASS, PROOF and CORRESPONDENCE INCONCLUSIVE.

## What the mutation test found in our own code

| Found | Change |
|---|---|
| The test for duplicate archive entries compared two differently written names and could never fire | fixed; control X03 |
| Several parts of joined conditions had no control | controls X01 to X11, X18, X19 |
| Two conditions were redundant | removed |

The X-controls were written during implementation. They are marked unregistered in the record.

## A check against real output

The reader expects exact lines of `check.sh`. To avoid refusing an honest replay over a wrong guess, upstream's real `check.sh --lean-kernel` was run on upstream's own small test project, and its output was put through the reader (control X17). One rule changed through this: step 3 accepts that one theorem uses fewer than three axioms, as long as both together use exactly the registered three.

## Deviations from the registration

- `K-STEP3` and `K-RAW-LEAN` as just described. Their registered controls S17 and S22 hold.
- Four answers beyond the table exist for what cannot be judged at all: `I-SEAL`, `I-READ`, `X-ERROR`, and INCONCLUSIVE for an absent archive. Controls X12 to X16 cover them.
- C15-3 and C15-4 run as a program of their own (`../f15-evidence/`), outside `hc_accept.sh`.
- The first start of the full run stopped at a download, because the test user could not read the sandbox's certificate file. Its console log is kept.

## Limits

- **A genuine replay archive does not exist yet.** The reader has seen synthetic fixtures, rehearsals, and the form of real output from a small project.
- A careful forgery that is consistent in every file can pass the checks. Provenance rests on the declared operator and on a seal row taken from the host's own console.
- `replay-pin.json` is empty, so the command line gives PROOF PASS for no archive at all.
- The registered `replay.sh` is unchanged, and its digest stays pinned. `RUN.md` still shows the old option `--replay-sha`; the present ones are `--replay-seal` and `--replay-operator`.

## A6d and A6f: the runner

| Test on the developer host | Outcome |
|---|---|
| A6d with 4 cases per form | REHEARSAL-PASS: 171 listed, 170 tested, the difference is `syscall`, 680 cases agree, 700 decoder instructions; peak 3.1 GiB |
| The A6d verdict on seven altered records | DEVIATION each time |
| A6f with a limit of 4 GiB | REHEARSAL-NOT_RUN: memory limit; all processes ended; evidence sealed |

The gates themselves are outstanding. [VPS-SMALL-GATES.md](VPS-SMALL-GATES.md) has the commands.
