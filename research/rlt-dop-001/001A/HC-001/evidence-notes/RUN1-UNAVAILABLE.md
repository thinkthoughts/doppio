# run1: seven files are unavailable

Recorded 2026-12-31 by decision of the reviewer. `evidence/attempts/run1/` and its manifest stay as sealed.

`run1/MANIFEST.sha256` lists nine files. Two are in the repository, and both have the listed digest: `agreement.jsonl` and `build.json`. The other seven are **UNAVAILABLE**. Why they were left out is not recorded. The temporary developer host that held them no longer exists, so they cannot be recovered from it.

| File | SHA-256 in the manifest of `run1` | State |
|---|---|---|
| `agreement-meta.json` | `62714b6e8268c13bc8087a26d0174c14a7a89ab02288e976ab06134a5727c00e` | UNAVAILABLE |
| `build-logs/M1.log` | `b29988dd30d7714aacc63d943e48ab0ec3bf6886f8f0527781fbb1bc9d837a48` | UNAVAILABLE |
| `build-logs/M2.log` | `7838ea63ee1de99d9989e2dc0cee777c853a5c914f6c46df52e74a4278080e3a` | UNAVAILABLE |
| `build-logs/M3.log` | `93f7096f0174042ce169bf12726cb4e3c2299178c1fca2bac33edb350840af73` | UNAVAILABLE |
| `build-logs/M4.log` | `18079dc2990e99299a7e9ca8288e808e3337e121ce1155dab3890911aac68745` | UNAVAILABLE |
| `build-logs/M5.log` | `e30677724c00447186b19656d4e440c991fe7027f3d3f67dd00e9a67045e0c82` | UNAVAILABLE |
| `measurements.json` | `23fd4f888c25cd25c7ed257923dece978cc138234e1ed9f171f53bb0751e6e27` | UNAVAILABLE |

**Effect.** `run1` cannot be assessed again as a whole: `dopv.py` would answer INCONCLUSIVE for it. Its one use, the con-leche run that was killed for memory (HC-D4), rests on `agreement.jsonl`, which is present. No category, control or criterion of HC-001 uses the seven files. The report's words "kept in `evidence/attempts/run1`" are to be read as "kept in part".

`res.json` in the same folder is the assessment of that run. The manifest of `run1` does not list it; the outer `evidence/MANIFEST.sha256` does.
