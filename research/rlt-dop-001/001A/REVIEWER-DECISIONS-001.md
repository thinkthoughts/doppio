# Reviewer decisions 001 — RLT-DOP-001A

**Reviewer:** Dan Hawkley. **Given:** 2026-12-24 18:36 America/Denver, on reconciliation commit `11b650f4c31d29d5b4fffdf541e81a128907330f`. Recorded by Claude from the reviewer's message.

| No. | Decision | Where it is carried out |
|---|---|---|
| 1 | The VPS configuration reading becomes a separately sealed addendum, kept apart from what the original run recorded | [VPS-CONFIG-001](addenda/VPS-CONFIG-001/ADDENDUM.md) |
| 2 | A6c is accepted as an explained environmental deviation, by explicit exception **RX-001** | below |
| 3 | The DOP-F13 and DOP-F14 upstream reports are approved, after final evidence and wording checks | [upstream-reports/](reconciliation/upstream-reports/) |
| 4 | They are posted as separate GitHub issues with commit-pinned evidence links, and the links are recorded here | [ISSUES.md](reconciliation/upstream-reports/ISSUES.md) |
| 5 | A6d requires upstream's default of 100 cases per form. The 20-case run stays as earlier evidence. | `replay/replay.sh` |
| 6 | A4 and A6f are required on the larger host. A5 runs as planned. A7 stays separate. | `replay/replay.sh` |
| 7 | The larger-host script is final once it has resource preflight, evidence sealing, interruption recovery and archive retrieval | [RUNBOOK.md](replay/RUNBOOK.md) |
| 8 | The €40 ceiling and the 12-hour window stand for the proposed Hetzner CCX53 | [RUNBOOK.md](replay/RUNBOOK.md) |

Provisioning, final acceptance of 001A and the start of 001B are **not** granted by these decisions.

## Exception RX-001 — A6c

| | |
|---|---|
| **Accepted as** | An explained environmental deviation |
| **Results kept** | Original run: 1 failure in 6,299. Rerun: 3 failures in 6,299. Both stay recorded as **failed**. |
| **Expectation kept** | Upstream's test and the registered requirement are unchanged: the group is required to pass |
| **Basis** | DOP-F13: the mechanism reproduced on a second host, the free-space arithmetic of the VPS trace, and the reading in VPS-CONFIG-001 |

**It covers** a `cmdline` case that meets all four conditions:

1. `--work-gib` is 60000 or 63000.
2. The native status is 125, where the test wants 0 or 3.
3. The cause is a refused reservation, "cannot map memory".
4. The host's `vm.mmap_rnd_bits` is 32.

**Everything else stays outside it.** In particular, any status 0 or 1 where the test wants another, any failure in another group, and any other size remain unexcused deviations.
