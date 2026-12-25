> **DRAFT, NOT POSTED AND INCOMPLETE.** The bracketed fields need the VPS archive. It should stay unsent until the cause is understood, or until we have a clear question for the maintainers.

# start-tests: `ENOMEM` on a 15 GiB Ubuntu 22.04 host

**Commit:** `519cff12133ef034313107a7b46c8822be52f905`. Binary `ad803a392c206e5ace44983dac0fac5e2b6b59371b280e47b41e69c58fa17bfa`.

**What we saw.** On one host, the group [group] deviated in the case [case]. The call [call and size] was refused with `ENOMEM`, and the run ended with status [status]. The test required [expected].

**Host.** Ubuntu 22.04, Linux [version], 15 GiB RAM, 8 GiB swap. `vm.overcommit_memory` [value], `vm.max_map_count` [value], `ulimit -v` [value], container limits [value].

**How to reproduce.** [exact command, seed and number of jobs]

**What we know.** `ENOMEM` is confirmed. We have not established why Linux refused the memory. The same groups pass on a second host (Ubuntu 24.04, Linux 6.18, 7.8 GiB RAM) when run one at a time.

**Our question.** [Is this case expected to pass on such a host, or should the test allow 125 here?]

**Scope.** We see no sign of a wrong verdict.

*Prepared with AI assistance (Claude) and reviewed by [name].*
