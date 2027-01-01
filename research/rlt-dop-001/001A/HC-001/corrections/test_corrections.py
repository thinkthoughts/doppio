#!/usr/bin/env python3
"""test_corrections.py --doppio-tree TREE --corrected DIR --tools DIR --exports DIR --out NEW [--packages DIR] [--set-bits] [--planted-runs N]

Controls C13, C14 and C15 of registration.json. One JSON line per control in <out>/corrections.jsonl. Run as an ordinary user.
--set-bits   the caller may change vm.mmap_rnd_bits with `sudo -n sysctl`. Only for a throwaway machine. Without it, the group runs at the
             host's own setting, and controls that need another one are NOT_RUN.
Exit 0: every control run here is as registered. 1: one is not. 3: all run are as registered and some were not run."""
import argparse, ast, hashlib, json, os, re, resource, shutil, subprocess, sys
ap = argparse.ArgumentParser()
for x in ("doppio-tree", "corrected", "tools", "exports", "out"): ap.add_argument("--" + x, required=True)
ap.add_argument("--packages"); ap.add_argument("--set-bits", action="store_true"); ap.add_argument("--planted-runs", type=int, default=3)
ap.add_argument("--only", default="C13,C15,C14"); ap.add_argument("--bits", type=int, help="the host's setting, if ordinary users cannot read it")
a = ap.parse_args()
for x in ("doppio_tree", "corrected", "tools", "exports", "out", "packages"): setattr(a, x, getattr(a, x) and os.path.abspath(getattr(a, x)))
os.mkdir(a.out)
old = {k: a.doppio_tree + "/" + p for k, p in (("run", "checker/start-tests/run.py"), ("planted", "tools/check-planted/planted.py"))}
new = {k: a.corrected + "/" + p for k, p in (("run", "checker/start-tests/run.py"), ("planted", "tools/check-planted/planted.py"))}
BIN = a.doppio_tree + "/checker/bin/doppio"
log = open(a.out + "/corrections.jsonl", "x"); tally = {"ok": 0, "deviation": 0, "not run": 0}

def keep(id, ok, observed):
    state = "not run" if ok is None else "ok" if ok else "deviation"; tally[state] += 1
    log.write(json.dumps({"id": id, "state": state, "observed": observed}, ensure_ascii=False) + "\n"); log.flush(); print(f"{state:9} {id}: {str(observed)[:230]}", flush=True)

def bits():
    try: return int(open("/proc/sys/vm/mmap_rnd_bits").read())
    except OSError: return a.bits
def set_bits(b): subprocess.run(["sudo", "-n", "sysctl", "-q", f"vm.mmap_rnd_bits={b}"], check=True)

count = 0
def group(script, limit_gib=None):
    """(last line, failures, rows) of one run of the cmdline group, seed 1."""
    global count; count += 1; d = f"{os.path.abspath(a.out)}/st{count}"
    pre = (lambda: resource.setrlimit(resource.RLIMIT_AS, (limit_gib << 30,) * 2)) if limit_gib else None
    p = subprocess.run([sys.executable, "-I", "-B", script, "--bin", BIN, "--tools", a.tools, "--exports", a.exports, "--out", d, "--groups", "cmdline", "--seed", "1", "--jobs", "2"],
                       capture_output=True, text=True, preexec_fn=pre)
    open(f"{a.out}/st{count}.log", "w").write(p.stdout + p.stderr)
    fails = [x.strip() for x in p.stdout.split("\n") if "cmdline: " in x and "start-tests" not in x]
    rows = sum(1 for x in open(d + "/results.tsv") if x.startswith("cmdline")) if os.path.exists(d + "/results.tsv") else None
    last = p.stdout.strip().split("\n")[-1]; shutil.rmtree(d, ignore_errors=True)       # the group's own inputs; the log stays
    return last, fails, rows, p.returncode

if "C13" in a.only:
    have = bits(); rows_seen = set()
    for id, script, b, n in (("C13-1", old["run"], 32, 3), ("C13-2", new["run"], 32, 6), ("C13-3", new["run"], 28, 2)):
        if a.set_bits: set_bits(b)
        elif have != b: keep(id, None, f"needs vm.mmap_rnd_bits {b}; the host has {have}"); continue
        rs = [group(script) for _ in range(n)]; rows_seen |= {r[2] for r in rs}; good = sum(r[0].startswith("start-tests: PASS") and r[3] == 0 for r in rs)
        fails = [f for r in rs for f in r[1]]
        if id == "C13-1": keep(id, good < n and all(re.search(r"6[03]000", f) for f in fails) and fails, {"passed": f"{good} of {n}", "failures": fails})
        else: keep(id, good == n, {"passed": f"{good} of {n}", "failures": fails[:5]})
    if a.set_bits: set_bits(have)
    last, fails, rows, rc = group(new["run"], 100); keep("C13-4", rc == 1 and len(fails) > 0, {"last": last, "failures": len(fails), "first": fails[:2]})
    keep("C13-7", rows_seen == {6299} if rows_seen else None, sorted(map(str, rows_seen)) or "no run of the group at the registered settings")

# the rules themselves, taken from the corrected file and from the text of the old condition
src = open(new["run"]).read(); tree = ast.parse(src); ns = {}
names = {"TOP", "RANDOM_PLACES", "E", "USAGE", "room", "either_way"}
for node in tree.body:
    n = {node.name} if isinstance(node, ast.FunctionDef) else {t.id for t in getattr(node, "targets", []) if isinstance(t, ast.Name)}
    if n & names: exec(compile(ast.Module([node], []), "run.py", "exec"), ns)
otext = open(old["run"]).read(); big = 1 << 47
conds = re.findall(r"(?:if|elif) (2 \* \(n << 30\) [^:]+):", otext); assert len(conds) == 2, conds
def before(n): return "either" if eval(conds[0], {"n": n, "big": big}) else "refused" if eval(conds[1], {"n": n, "big": big}) else "fits"
said = ns["E"]["no_map"] + ns["USAGE"]; ew = ns["either_way"]
if "C13" in a.only:
    bad = [ew(139, "", {0, 3}), ew(2, "", {0, 3}), ew(None, "", {0, 3}), ew(125, "other" + ns["USAGE"], {0, 3}), ew(1, "", {0, 3}), ew(125, "", {0, 3})]
    keep("C13-5", not any(bad) and ew(0, "", {0, 3}) and ew(125, said, {0, 3}), {"refused": bad.count(False), "of": len(bad)})
    diff = {}
    for n in range(1, 65537):
        x, y = before(n), ns["room"](n)
        if x != y: diff.setdefault(f"{x}->{y}", []).append(n)
    span = {k: [v[0], v[-1], len(v)] for k, v in diff.items()}; band = [n for n in range(1, 65537) if ns["room"](n) == "either"]
    keep("C13-6", span == {"fits->either": [56833, 64000, 7168], "either->refused": [65536, 65536, 1]} and (band[0], band[-1]) == (56833, 65535), {"changed": span, "band": [band[0], band[-1]]})
if "C15" in a.only:
    keep("C15-1", before(65536) == "either" and all(before(n) != "refused" for n in range(1, 65537)), "old rule at 65536: " + before(65536))
    keep("C15-2", ns["room"](65536) == "refused", "corrected rule at 65536: " + ns["room"](65536) + "; status 0 is then no outcome (want=125)")

if "C14" in a.only:
    def imports(folder, m, seen):
        p = f"{folder}/{m.replace('.', '/')}.lean"
        if m in seen or not os.path.isfile(p): return seen
        seen.add(m)
        for x in open(p).read().split("\n"):
            w = x.split()
            if w[:1] == ["import"] or w[:2] == ["public", "import"]: imports(folder, w[-1], seen)
        return seen
    def planted(script, tag, check=None):
        top = f"{os.path.abspath(a.out)}/planted-{tag}"
        p = subprocess.run([sys.executable, "-I", "-B", script, top, "--check", check or a.doppio_tree + "/check.sh", "--doppio", BIN, "--packages", a.packages], cwd=a.doppio_tree, capture_output=True, text=True)
        open(f"{a.out}/planted-{tag}.log", "w").write(p.stdout + p.stderr); return top, p
    def unbuilt(script, top, first):
        """Modules that several cases of the parallel pool reach and that nothing builds first. Reads the case table of the script itself."""
        t = ast.parse(open(script).read()); env = {}
        for node in t.body:                       # the module's tables, without its main()
            if isinstance(node, (ast.Import, ast.ImportFrom, ast.Assign, ast.FunctionDef)) or isinstance(node, ast.For):
                try: exec(compile(ast.Module([node], []), script, "exec"), env)
                except Exception: pass
        use = {}
        for name, (module, _, _, _, _, _, change) in env["CASES"].items():
            seen = set()
            for w in [module] + " ".join(str(change.get(k) or "") for k in env["MODULES"]).split(): imports(top, w, seen)
            for m in seen: use.setdefault(m, []).append(name)
        built = set()
        for m in first: imports(top, m, built)
        return {m: v for m, v in use.items() if len(v) > 1 and m not in built and m not in ("Good", "Def")}
    if not a.packages: [keep(f"C14-{k}", None, "needs --packages") for k in range(1, 6)]
    else:
        scores, tops = [], []
        for k in range(a.planted_runs):
            top, p = planted(new["planted"], f"c{k}"); tops.append(top); scores.append((p.returncode, p.stdout.strip().split("\n")[-1]))
        text = open(f"{a.out}/planted-c0.log").read(); first = re.search(r"^built first: ?(.*)$", text, re.M)[1].split()
        o = open(old["planted"]).read(); t = {}
        for node in ast.parse(o).body:
            try: exec(compile(ast.Module([node], []), "p", "exec"), t) if not isinstance(node, ast.If) else None
            except Exception: pass
        uses = [{m for m in f"{c[0]} {' '.join(str(c[6].get(k) or '') for k in t['MODULES'])}".split()} for c in t["CASES"].values()]
        ofirst = sorted(m for m in set().union(*uses) - {"Good"} if sum(m in u for u in uses) > 1) + ["Cases.Stale", "Cases.CThm2"]
        u = unbuilt(old["planted"], tops[0], ofirst); keep("C14-1", list(u) == ["Cases.BadUsed"], u)
        u = unbuilt(new["planted"], tops[0], first + ["Cases.Stale", "Cases.CThm2"]); keep("C14-2", u == {}, {"left": u, "built first": first})
        keep("C14-3", all(rc == 0 and "119 of 119" in s for rc, s in scores), scores)
        olean = tops[0] + "/.lake/build/lib/lean/Cases/BadUsed.olean"; outs = [os.path.getmtime(f"{tops[0]}/out/{c}.txt") for c in ("also-other-definition", "other-definition")]
        firstout = os.path.getmtime(tops[0] + "/out/good.txt"); keep("C14-4", os.path.getmtime(olean) < firstout < min(outs), {"seconds before the first case ended": round(firstout - os.path.getmtime(olean), 1)})
        fake = os.path.abspath(a.out) + "/always.sh"; open(fake, "x").write('#!/bin/bash\necho "CHECKED: everything"\nexit 0\n'); os.chmod(fake, 0o755)
        _, p = planted(new["planted"], "always", fake); wrong = p.stdout.count("WRONG "); keep("C14-5", p.returncode == 1 and wrong > 50, {"exit": p.returncode, "WRONG": wrong})
log.close(); print(tally); sys.exit(1 if tally["deviation"] else 3 if tally["not run"] else 0)
