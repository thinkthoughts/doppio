# A6d and A6f on the VPS

Run after HC-001 ([VPS-002.md](../VPS-002.md)), one gate at a time, as an ordinary user, with other heavy work off the host. `COMMIT` is the full hash from the hand-over message.

```bash
git clone --branch rlt-dop-001a-hc1-amendment-002 https://github.com/thinkthoughts/doppio ~/dop-gates-src && cd ~/dop-gates-src
git checkout -q --detach COMMIT && git rev-parse HEAD && git status --porcelain | wc -l      # the hash, then 0
S=research/rlt-dop-001/001A/HC-001/vps/small_gates.sh
```

Python 3.12 for A6d, if the system has an older one (into your own home folder):

```bash
python3 -m pip install --user uv && ~/.local/bin/uv python install 3.12
export PYTHON312=$(~/.local/bin/uv python find 3.12); "$PYTHON312" --version
```

`REUSE` is the work folder of the finished HC-001 run, if that run was made without `--reuse`; its binutils and Lean are read only. Without it, leave `--reuse` out and both are downloaded and built.

```bash
REUSE=$(ls -d ~/hc-001-*-src | tail -1); REUSE=${REUSE%-src}
T=$(date -u +%Y%m%dT%H%M%SZ)
bash $S --work ~/a6d-$T --gate A6d --reuse "$REUSE" --preflight
bash $S --work ~/a6d-$T --gate A6d --reuse "$REUSE" 2>&1 | tee ~/a6d-$T.console.log; echo "exit ${PIPESTATUS[0]}" | tee -a ~/a6d-$T.console.log

bash $S --work ~/a6f-$T --gate A6f --reuse "$REUSE" --preflight
bash $S --work ~/a6f-$T --gate A6f --reuse "$REUSE" 2>&1 | tee ~/a6f-$T.console.log; echo "exit ${PIPESTATUS[0]}" | tee -a ~/a6f-$T.console.log
```

| | A6d | A6f |
|---|---|---|
| Needs | 15 GiB available memory, 32 GiB free disk (20 stay free), Python 3.12 | 23 GiB available memory, 32 GiB free disk |
| Stops at | 12 GiB, 4 h, or under 3 GiB left on the host | 20 GiB, 4 h, or under 3 GiB left |
| PASS line | `171 forms listed, 170 tested, the difference is syscall; 17000 cases agree; 100 of 100 planted differences; 17500 decoder instructions, … refused, 0 differ` | `byte layer generated again and its theorems built` |

Exit 0 is PASS, 1 DEVIATION, 2 host or download, 3 NOT_RUN (a limit). A limit says something about the host alone. Its peak is in `*-resources.json`, and another limit would be a new decision.

Return both `*-evidence.tar.gz` and both console logs, whatever the result. Check an archive with the two digests and the file count from its console log:

```bash
python3 -I -B research/rlt-dop-001/001A/reconciliation/verify_archive.py ~/a6d-$T/A6d-evidence.tar.gz ARCHIVE_SHA MANIFEST_SHA FILES | tail -1
```
