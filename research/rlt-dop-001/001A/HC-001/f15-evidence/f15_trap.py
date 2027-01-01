"""f15_trap.py <doppio clone> <start-test tools> <con-leche tests/e2e> <M-verdict0.elf of f15_planted_faults.py>, in an empty scratch folder.
1. Upstream's run.py with the body of the strict branch replaced by an exit, seeds 1 to 3: the group passes if the branch is never reached.
2. The same trap with the first condition switched off: the trap must fire, which shows that it works.
3. The planted copy that prints `verdict 0` at 65536, on a file that the pinned binary rejects."""
import glob, hashlib, os, subprocess, sys
R, TOOLS, E2E, M = map(os.path.abspath, sys.argv[1:5]); BIN = R + "/checker/bin/doppio"
src = open(R + "/checker/start-tests/run.py").read()
print("run.py", hashlib.sha256(src.encode()).hexdigest()); print("pinned binary", hashlib.sha256(open(BIN, "rb").read()).hexdigest())
strict = 'traced("cmdline", case, args_, want=125, want_err=E["no_map"], want_path=name)'; first = "if 2 * (n << 30) > big - (3 << 40):"
assert src.count(strict) == src.count(first) == 1
trap = src.replace(strict, 'raise SystemExit("STRICT BRANCH REACHED")')
open("trap.py", "w").write(trap); open("trap_open.py", "w").write(trap.replace(first, "if False:"))
def group(script, out, seed):
    p = subprocess.run([sys.executable, "-I", "-B", script, "--bin", BIN, "--tools", TOOLS, "--exports", E2E, "--out", out, "--groups", "cmdline", "--seed", str(seed), "--jobs", "2"], capture_output=True, text=True)
    return f"exit {p.returncode}  " + (p.stdout + p.stderr).strip().splitlines()[-1]
for s in (1, 2, 3): print(f"trap, seed {s}:", group("trap.py", f"t{s}", s), flush=True)
print("trap with the first condition off, seed 1:", group("trap_open.py", "t0", 1))
run = lambda b, n, f: subprocess.run([b, "--work-gib", n, f], capture_output=True, text=True)
bad = next(f for f in sorted(glob.glob(E2E + "/*.ndjson"), key=os.path.getsize) if os.path.getsize(f) > 400 and run(BIN, "21", f).returncode == 1)
print("file", os.path.basename(bad))
for name, b, n in (("pinned", BIN, "21"), ("pinned", BIN, "65536"), ("planted", M, "21"), ("planted", M, "65536")):
    p = run(b, n, bad); print(f"{name:8} --work-gib {n:6} exit {p.returncode:3}  {(p.stdout + p.stderr).splitlines()[0]}")
