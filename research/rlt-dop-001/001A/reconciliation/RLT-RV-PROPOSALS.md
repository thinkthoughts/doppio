# Proposed RLT-RV requirements from RLT-DOP-001A

**State:** proposals, registered here on 2026-12-24. Nothing is implemented, and the RLT-RV repository is unchanged. RV-DEV-017 and 018 are already used on an RLT-RV registration branch, so new entries begin at 019. The IDs are provisional until entered in RLT-RV's `BACKLOG.md`.

| ID | Requirement | Relation to the backlog | Acceptance target |
|---|---|---|---|
| **RV-DEV-019** | **Protected execution inputs.** The digest is taken from the bytes the checker executes and reads, protected for the whole run. | New; strengthens RV-DEV-003 and 007 | A file swapped during a run and restored afterwards is caught (V10). Writes to protected inputs are refused (V11). A run from ordinary paths cannot be admitted (V12). Large inputs have a named mode. The record states the mode and its limits: root and same-account debuggers. |
| **Extension of RV-DEV-002 and 012** | **Declaration coverage.** A separate parser lists the declarations in the checked bytes, and registered targets must be among them. | Both entries exist, so no new ID | An empty file, a header alone, a cut export and a misspelt target all fail to be admitted (I01, I02, I03, I05). A name used and left undeclared is reported (R-6). A whole-file acceptance is marked as such, and a rejection is assigned to no single declaration. |
| **RV-DEV-020** | **Configurable virtual-address policy.** Address space, resident memory and swap are separate registered limits, set per engine. | New; related to RV-DEV-010 | Doppio starts under a resident limit while about 42 GiB of address space is reserved. The present 4096 MiB cap stays the default elsewhere. A refused allocation gives INCONCLUSIVE here and ERROR in RLT-RV 1.0.0, never PASS or FAIL. The record keeps the limits, `vm.overcommit_memory`, `vm.mmap_rnd_bits` and the native status. |

**Evidence:** `001A/evidence/A6b-controls/runs.jsonl` for V07, V10–V12 and I01–I05; `reconciliation/evidence-f13/` for DOP-F13.

**Order:** all three come before gate E1 in 001E. Until a rule is registered and accepted in RLT-RV, a Doppio exit 0 stays short of an RLT-RV-admitted PASS.
