#!/usr/bin/env python3
"""run_controls.py --doppio FILE [--con-leche FILE --con-leche-pin SHA] --fixtures <con-leche tests/e2e> --out <new folder>
                   [--filter <start-tests filter program>] [--arena <folder with good/ and bad/>]

Runs the frozen controls of controls.json and the harness controls V01-V12, I07-I09. One JSON line per run in runs.jsonl,
every row kept. Exit 0: every hard expectation and every harness control held. 1: one did not. Soft deviations are listed.
"""
import argparse, fcntl, hashlib, json, os, subprocess, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rlt_run import execute, judge, seal

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PIN = "ad803a392c206e5ace44983dac0fac5e2b6b59371b280e47b41e69c58fa17bfa"
ARENA_DECLINES = {"bad/tutorial/047_inductBadNonSort2", "bad/tutorial/140_falseFromUnsafe", "bad/tutorial/141_falseFromPartial",
                  "good/other/level-index-out-of-order", "good/other/sparse-name-index", "good/tutorial/034_letTypeDep",
                  "good/tutorial/035_letRed", "good/tutorial/107_proofIrrelevanceUnderBinder"}
ap = argparse.ArgumentParser()
for x in ("doppio", "con-leche", "con-leche-pin", "fixtures", "out", "filter", "arena"):
    ap.add_argument("--" + x, required=x in ("doppio", "fixtures", "out"))
a = ap.parse_args()
a.doppio = os.path.abspath(a.doppio)
os.mkdir(a.out)
sha = lambda b: hashlib.sha256(b).hexdigest()
spec = json.load(open(HERE + "/controls.json"))
log = open(a.out + "/runs.jsonl", "x")
hard, softs, counts = [], [], {}


def keep(id, rec, verdict, ok, kind, expected):
    row = {"id": id, "expected": expected, "ok": ok, "kind": kind, **verdict, "run": rec}
    if row["run"].get("roster"):
        row["run"]["roster"] = {k: v for k, v in row["run"]["roster"].items() if k != "members"}
    log.write(json.dumps(row, ensure_ascii=False) + "\n")
    log.flush()
    group = id.split(":")[0]
    counts.setdefault(group, [0, 0])[0 if ok else 1] += 1
    if not ok:
        (hard if kind == "hard" else softs).append(f"{id}: native {rec['native']}, study {verdict['study']}; expected {expected}")


# 1. the registered files
path = lambda c: (a.fixtures if c["source"].startswith("con-leche") else HERE + "/inputs") + "/" + c["file"]
for c in spec["controls"]:
    if sha(open(path(c), "rb").read()) != c["sha256"]:
        sys.exit(f"stop: {c['id']} {path(c)} is not the registered file")
engines = [("doppio", a.doppio, PIN)] + ([("con-leche", getattr(a, "con_leche"), a.con_leche_pin)] if a.con_leche else [])
for e, exe, pin in engines:
    for c in spec["controls"]:
        rec = execute(e, exe, path(c), spec["limits"]["seconds"])
        v = judge(rec, pin, c["sha256"], c["targets"])
        x = c["expect"][e]
        if x.get("never_0"):
            keep(f"{e}:{c['id']}:never-0", dict(rec), v, rec["native"] != 0, "hard", "never 0")
        keep(f"{e}:{c['id']}", dict(rec), v, rec["native"] == x["native"], "soft", f"native {x['native']}")
        if e == "doppio":
            keep(f"study:{c['id']}", dict(rec), v, v["study"] == c["expect"]["doppio_study"], "soft", c["expect"]["doppio_study"])

# 2. the harness, with programs in place of a checker. All hard.
good = next(c for c in spec["controls"] if c["id"] == "P07")
bad = next(c for c in spec["controls"] if c["id"] == "N01")
G, B = path(good), path(bad)


def stub(name, text):
    p = f"{a.out}/{name}.sh"
    with open(p, "x") as f:
        f.write("#!/bin/sh\n" + text + "\n")
    os.chmod(p, 0o755)
    return p, sha(open(p, "rb").read())


def check(id, want, rec, pin, inp=good, extra=True):
    v = judge(rec, pin, inp["sha256"], inp["targets"])
    keep("harness:" + id, rec, v, v["study"] == want and bool(extra) and not v["rlt_rv_admitted"], "hard", want)


p, h = stub("V01", 'echo "verdict 0"; exit 0')
check("V01", "INCONCLUSIVE", execute("doppio", p, G, 10), PIN)
flipped = a.out + "/V02.doppio"
data = bytearray(open(a.doppio, "rb").read()); data[-1] ^= 1
open(flipped, "xb").write(data)
fd, got, _ = seal(flipped, "flipped")
os.close(fd)
keep("harness:V02", {"native": "refused before execution" if got != PIN else "would run", "exe_sha256": got}, {"study": "INCONCLUSIVE"},
     got != PIN, "hard", "refused before execution")
p, h = stub("V03", 'echo "verdict 0"; exit 1')
check("V03", "FAIL", r := execute("doppio", p, G, 10), h)
p, h = stub("V04", "exit 0")
check("V04", "PASS", r := execute("doppio", p, G, 10), h, extra=judge(r, h, good["sha256"], good["targets"])["notes"])
p, h = stub("V05", "kill -SEGV $$")
check("V05", "INCONCLUSIVE", execute("doppio", p, G, 10), h)
p, h = stub("V06", "sleep 30; exit 0")
check("V06", "TIMEOUT", execute("doppio", p, G, 1), h)
check("V07", "INCONCLUSIVE", r := execute("doppio", a.doppio, G, 60, as_mib=4096), PIN, extra=True)
keep("doppio:V07", r, judge(r, PIN, good["sha256"], good["targets"]), r["native"] == 125, "soft", "native 125")
p, h = stub("V08", 'echo "verdict 1"; exit 1')
r = execute("doppio", p, G, 10, tee=True)
check("V08", "FAIL", r, h, extra=r["pipeline_last_exit"] == 0)
p, h = stub("V09", f'echo "con-leche: accepted {good["roster_records"] - 1} declarations (--verified)"; exit 0')
check("V09", "INCONCLUSIVE", execute("con-leche", p, G, 10), h)

# V10: a file swapped in for the run and put back afterwards. Digests of the path agree before and after, and the
# checker read other bytes. The sealed run uses the bytes it hashed.
swap = a.out + "/V10.ndjson"
open(swap, "xb").write(open(B, "rb").read())
before = sha(open(swap, "rb").read())
os.rename(swap, swap + ".kept"); open(swap, "xb").write(open(G, "rb").read())
naive = subprocess.run([a.doppio, swap], stdout=subprocess.DEVNULL).returncode
os.remove(swap); os.rename(swap + ".kept", swap)
after = sha(open(swap, "rb").read())
r = execute("doppio", a.doppio, swap, 60)
v = judge(r, PIN, bad["sha256"], bad["targets"])
keep("harness:V10", {**r, "naive_status": naive, "naive_digests_agree": before == after}, v,
     naive == 0 and before == after and v["study"] == "FAIL", "hard", "path digests miss the swap (status 0); the sealed run gives FAIL")
# V11: writing to, growing or shrinking the sealed copy
fd, _, n = seal(G, "seal-test")
refused = 0
for act in (lambda: os.pwrite(fd, b"x", 0), lambda: os.ftruncate(fd, 0), lambda: os.ftruncate(fd, n + 1),
            lambda: os.close(os.open(f"/proc/self/fd/{fd}", os.O_WRONLY)) or os.write(os.open(f"/proc/self/fd/{fd}", os.O_WRONLY), b"x")):
    try:
        act()
    except OSError:
        refused += 1
keep("harness:V11", {"native": f"{refused} of 4 changes refused"}, {"study": "-"}, refused == 4, "hard", "4 of 4 refused")
check("V12", "INCONCLUSIVE", execute("doppio", a.doppio, G, 60, protect=False), PIN)

# I07: the path is replaced while the run goes on
mv = a.out + "/I07.ndjson"
open(mv, "xb").write(open(G, "rb").read())
stop = threading.Event()


def churn():
    k = 0
    while not stop.is_set():
        with open(mv + ".new", "wb") as f:
            f.write(open(B if k % 2 == 0 else G, "rb").read())
        os.replace(mv + ".new", mv)
        k += 1


bad_mix = 0
t = threading.Thread(target=churn); t.start()
for _ in range(40):
    r = execute("doppio", a.doppio, mv, 60)
    want = {good["sha256"]: 0, bad["sha256"]: 1}.get(r["input_sha256"])
    bad_mix += want is None or r["native"] != want
stop.set(); t.join()
keep("harness:I07", {"native": f"{40 - bad_mix} of 40 runs agree with the digest of the bytes they used"}, {"study": "-"}, bad_mix == 0, "hard", "40 of 40")
# I08: a pipe
raw = open(G, "rb").read()
q = subprocess.run([a.doppio, "/dev/stdin"], input=raw, stdout=subprocess.DEVNULL).returncode
keep("doppio:I08", {"native": q}, {"study": "-"}, q == 0, "soft", "native 0, as for the ordinary file")
# I09: a filter answers `read` (number 0) with 0
if a.filter:
    q = subprocess.run([a.filter, "0", a.doppio, B], stdout=subprocess.DEVNULL).returncode
    keep("doppio:I09", {"native": q}, {"study": "-"}, q == 0, "soft", "native 0 on a bad file, outside the contract (T-07)")
    check("I09", "INCONCLUSIVE", {**execute("doppio", a.doppio, B, 60), "native": q, "seccomp": 2, "simulated": "status of the filtered run"}, PIN, bad)

# 3. the arena set
if a.arena:
    files = sorted(os.path.join(d, f)[len(a.arena.rstrip("/")) + 1:] for d, _, fs in os.walk(a.arena) for f in fs if f.endswith(".ndjson"))

    def one(f):
        return f, execute("doppio", a.doppio, a.arena + "/" + f, 120)
    with ThreadPoolExecutor(1) as pool:
        for f, r in pool.map(one, files):
            v = judge(r, PIN, r["input_sha256"], [r["roster"]["last"]] if r.get("roster") and r["roster"]["last"] else [])
            want = 2 if f[:-7] in ARENA_DECLINES else 0 if f.startswith("good/") else 1
            keep("arena-" + f.split("/")[0] + ":" + f, r, v, r["native"] == want, "soft", f"native {want}")

log.close()
with open(a.out + "/SUMMARY.txt", "x") as s:
    for k, (y, n) in counts.items():
        print(f"{k}: {y} as expected, {n} not", file=s)
    print("hard failures:", *(hard or ["none"]), sep="\n  ", file=s)
    print("soft deviations:", *(softs or ["none"]), sep="\n  ", file=s)
print(open(a.out + "/SUMMARY.txt").read())
sys.exit(1 if hard else 0)
