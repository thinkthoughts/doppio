# HC-001 amendment 001

**Registered 2026-12-24, before the changes it describes.** `REGISTRATION.md` and `registration.json` stay as registered at `e774f98b`. Controls are in `amendment-001.json`.

| ID | Found | Change |
|---|---|---|
| HC-D1 | **A path to a false PASS in the first draft of `dopv.py`**, found by reading it. A replay with A4 PASS and A5 DEVIATION gave PROOF PASS and mentioned A5 only as a note. No registered control covered it. | A5 DEVIATION gives FAIL (P15). A5 NOT_RUN stays allowed and is named (P16). |
| HC-D2 | IDENTITY covered the committed binary only through the Git tree id, which is SHA-1. | Its SHA-256 is recorded and compared (B7). |
| HC-D3 | The frozen parser in `001A/harness/rlt_run.py` stops with a RecursionError on input X22. The first run classed it HARNESS_FAILURE, as registered. | `dopv.py` turns this into "no roster". `rlt_run.py` stays unchanged. |
| HC-D4 | In the first run the kernel killed con-leche on `good/perf/magma-list-deep-n36`. It needs 5.7 GiB there, and the planted tests ran beside it on a 7.8 GiB host. Classed HARNESS_FAILURE, as registered. | Comparison runs go one at a time, and the script asks for 7 GiB of available memory. The first run is kept in `evidence/attempts/`. |
