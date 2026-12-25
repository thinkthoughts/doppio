# Runs behind DOP-F14

Host: 2 threads, 7.8 GiB RAM, Linux 6.18, Lean and Lake 4.37.0. 2026-12-24. "Load" is three processes running Lean on a small file.

| Run | Script | Start offset | Load | Module built before | Rounds | Failed |
|---|---|---|---|---|---:|---:|
| t1 | `race.py` | none | no | no | 150 | 0 |
| t2 | `race.py --prebuilt` | none | no | yes | 60 | 0 |
| t3 | `race_stagger.py`, first version | 0–250 ms | yes | no | 260 | 7 |
| c1 | `race_stagger.py --prebuilt` | 0–250 ms | yes | yes | 260 | 0 |
| t4 | `race_stagger.py` | 0–250 ms | yes | no | 130 | 1 |

t1, t2 and t3 were read from the terminal; `control.log` and `treat2.log` are the saved outputs of c1 and t4. The first version of `race_stagger.py` (SHA-256 `c3026c4f66296e3040be14295e4367268cfbf533f25ad14fe6ea8a6de77a332b`) differs from the kept one only in saving no failure logs.
