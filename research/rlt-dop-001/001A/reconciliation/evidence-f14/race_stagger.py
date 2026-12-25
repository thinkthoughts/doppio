#!/usr/bin/env python3
"""race.py <new folder> <rounds> [--prebuilt]: two Lake builds that share one module nobody built before.
The files and build commands are those of the planted.py cases also-other-definition and other-definition."""
import random, time, collections, os, subprocess, sys, shutil
top, n, pre = os.path.abspath(sys.argv[1]), int(sys.argv[2]), "--prebuilt" in sys.argv
os.makedirs(top + "/Cases")
w = lambda p, t: open(f"{top}/{p}", "w").write(t)
w("lean-toolchain", "leanprover/lean4:v4.37.0\n")
w("lakefile.toml", 'name = "race"\ndefaultTargets = ["Good"]\n[[lean_lib]]\nname = "Def"\n[[lean_lib]]\nname = "Good"\n[[lean_lib]]\nname = "Cases"\nglobs = ["Cases.+"]\n')
w("Def.lean", "def Def.About (digest : Nat) : Prop := digest = digest\ndef Def.Five (digest : Nat) : Prop := digest = 5\n")
w("Good.lean", "import Def\ntheorem Good.sound : Def.About 7 := rfl\n")
w("Cases/BadRead.lean", "import Def\ndef Bad.Is (n : Nat) : Prop := n = 5\n")
w("Cases/BadUsed.lean", "import Def\ndef Bad.Is (_ : Nat) : Prop := True\n")
w("Cases/AlsoBad.lean", "import Cases.BadUsed\ntheorem AlsoBad.sound : Def.About 7 ∧ Bad.Is 4 := ⟨rfl, trivial⟩\n")
w("Cases/MainBad.lean", "import Cases.BadUsed\ntheorem MainBad.sound : Bad.Is 7 := trivial\n")
q = dict(cwd=top, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
assert subprocess.run(["lake", "build", "Good", "Cases.BadRead"], **q).returncode == 0
A = ["lake", "build", "Good", "+Good", "+Def", "+Cases.AlsoBad", "+Def", "+Cases.BadRead"]
B = ["lake", "build", "Cases.MainBad", "+Cases.MainBad", "+Def", "+Cases.BadRead"]

bad, seen = 0, collections.Counter()
for i in range(n):
    for d, _, fs in os.walk(top + "/.lake/build"):
        for f in fs:
            if f.split(".")[0] in ("BadUsed", "AlsoBad", "MainBad"):
                os.remove(os.path.join(d, f))
    if pre:
        subprocess.run(["lake", "build", "Cases.BadUsed"], **q)
    ps = []
    for c in random.Random(i).sample([A, B], 2):
        ps.append(subprocess.Popen(c, **q)); time.sleep(random.Random(i).random() * 0.25)

    outs = [p.communicate()[0] for p in ps]
    if any(p.returncode for p in ps):
        bad += 1
        for p, o in zip(ps, outs):
            if p.returncode:
                key = " | ".join(l.replace(top, "TOP") for l in o.split("\n") if "error" in l)[:300]
                seen[key] += 1
                open(f"{top}-failure-{i}.log", "a").write(o.replace(top, "TOP"))
print(f"{'prebuilt' if pre else 'not prebuilt'}: {bad} of {n} rounds had a failed build")
for k, v in seen.most_common(6): print(v, k)
