# VPS acceptance, 001A2

For an independent operator on the existing Ubuntu 22.04 VPS (15 GiB RAM, 8 GiB swap), as an ordinary user.

```
git clone --branch rlt-dop-001a https://github.com/thinkthoughts/doppio rlt-dop
cd rlt-dop
git checkout <the commit under review>
bash research/rlt-dop-001/001A/vps/vps_accept.sh --preflight
bash research/rlt-dop-001/001A/vps/vps_accept.sh
```

| | |
|---|---|
| **Disk** | about 14 GB used, and 20 GB left free: 34 GB in all. `--reserve-gib N` lowers the reserve as a deliberate choice. |
| **Memory** | 6 GiB available |
| **Time** | 26 minutes in our 2-thread test, plus download time |
| **Packages** | git curl python3 gcc g++ make xz-utils zstd binutils llvm. The script lists what is missing and stops; an administrator installs it. |
| **Downloads** | binutils 2.41, Lean 4.37.0 (661 MB) and the arena set, each checked against a registered SHA-256; con-leche by commit |
| **Writes** | only its own new work folder. It deletes nothing. |

**Covers:** A1, A2, five local rebuilds, A6a, A6b, A6c, A6e. **Reports as outstanding:** A4, A5, A6f, A7. The processor test (A6d) needs Python 3.12 and hours: `PYTHON312=/path/to/python3.12 … --forms`.

**Cross-host determinism (A3)** holds when the digest in the VPS's `A3-matrix/matrix.tsv` equals `ad803a39…17bfa`, as it does here.

**Evidence:** the script ends with two SHA-256 values, for the manifest and the archive. Record both before review.

**Tested:** end to end as an ordinary user with Python 3.10.20 and LLVM 14, the versions that match Ubuntu 22.04. The operating system in that test was Ubuntu 24.04, so the VPS will be the first run on 22.04 itself. The disk threshold was raised from 9 to 14 GB after the test.
