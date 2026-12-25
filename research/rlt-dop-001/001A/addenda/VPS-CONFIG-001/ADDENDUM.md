# Evidence addendum VPS-CONFIG-001

A configuration reading from the VPS, supplementing the two archives reconciled at `11b650f4`. It is sealed separately and changes neither archive.

| | |
|---|---|
| **Source** | Dan Hawkley, reviewer, by message |
| **Received** | 2026-12-24 18:36 America/Denver (2026-12-25 01:36 UTC) |
| **Nature** | Read-only reading. The reviewer states that no kernel setting was changed. |
| **Content** | `observation.txt`, transcribed from the message. The shell prompt is left out because it names the host. |

## What was recorded when

| Setting | Original run, 20:43–20:58 UTC | Diagnostic run, 23:02 UTC | This reading, by 01:36 UTC the next day |
|---|---|---|---|
| `vm.mmap_rnd_bits` | not recorded | not recorded | **32** |
| `kernel.randomize_va_space` | not recorded | not recorded | **2** |
| `vm.overcommit_memory` | not recorded | 0 | not read |

**This is the configuration at the time of the reading.** It is not a record of the configuration during the earlier runs.

## What links it to the earlier runs

- **Diagnostic run:** its trace carries independent evidence. The first region ended 10.4 TiB below the top of the address space. Under Linux's usual layout, a setting of 31 reaches at most 8 TiB, so that process ran with 32.
- **Original run:** it left no trace. It failed at 63000 with status 125, as the later runs did. That the setting was 32 then is an inference from the same host, the same day and the reviewer's statement.
