# RLT-DOP-001A2 — VPS reconciliation

**2026-12-24. OPEN: the archives have not been received here.** The reviewer's message gives their digests. Neither archive was attached to it or present on any branch of this repository, so the contents have not been inspected.

Two states are kept apart below. **Reported** means the reviewer states it. **Inspected** means the evidence was read here.

## Evidence identities

| Evidence | SHA-256 | State here |
|---|---|---|
| Original VPS acceptance archive | `1adc8cce4c06e9eb0c0b57c27bdb5cf35bfdb3538b61fee612c6842a61854168` | Reported |
| Diagnostic addendum archive | `95b905b6e0df623122daeda172b66f692e8c8c52d631eade6a3ea8589682dc36` | Reported; ChatGPT is reported to have verified it |
| Diagnostic manifest, 15 files | `06570821dad59ca219896251ff43d306965c17e0f9f86b89137d90f34a795285` | Reported; as above |
| Developer evidence manifest | `b30fa2018407657cccacfd2e54cc73abc42d3e6daf1cdde2474a97a3d51d1ac8` | Inspected; unchanged since `0e8c21d1` |

## Results side by side

| Gate | Developer host | VPS | Classification |
|---|---|---|---|
| A1, A2, A3, A6a, A6b | Reproduced | Results absent from the message | Awaiting the archive |
| A6c Start tests | Passed after two reruns | Reported deviation with `ENOMEM` | **Deviation.** The reviewer confirms `ENOMEM`. The deeper cause is open. |
| A6e `planted.py` | 119 of 119 as an ordinary user | Reported 118 of 119, then 119 of 119 on rerun | **Passed on rerun**, with the first result kept. Cause open. |

The two hosts' trouble looks alike and must be kept separate. On the developer host, A6c first failed because the kernel killed processes, and A6e first scored 118 because the test ran as root. Whether either explanation touches the VPS is unknown.

Neither deviation shows a violation of logical soundness. No native exit 0 from either host is RLT-RV-admitted.

## To close this

1. Receive both archives.
2. Run `verify_archive.py` on each. For the addendum:
   ```
   python3 verify_archive.py <file> 95b905b6e0df623122daeda172b66f692e8c8c52d631eade6a3ea8589682dc36 06570821dad59ca219896251ff43d306965c17e0f9f86b89137d90f34a795285 15
   ```
3. Read the VPS gate table, rebuild matrix and control records, and complete the table above.
4. Fill in DOP-F13, and name the planted case that failed for DOP-F14.

The verifier was tested on our own sealed archive (accepted) and with a wrong digest (refused).
