"""fixture.py: a complete SYNTHETIC replay archive in the layout of replay.sh, and the one-defect variants of amendment 002.

Invented text. It tests ingest.py and says nothing about Doppio. It carries the marker SYNTHETIC, which the command line refuses."""
import copy, hashlib, io, json, os, tarfile
import ingest
sha = lambda b: hashlib.sha256(b).hexdigest()
enc = lambda v: v if isinstance(v, bytes) else v.encode()
COMMIT = "4c580b2c95d3cc021dc0ce5002bd9489f12949d9"     # holds the pinned replay files; here only as a value that exists
EXPORT, N, SIZE = "5a" * 32, 84211, 11043217765
OPERATOR = "fixture, no person and no host"
STATEMENT = "_root_.System.Platform.numBits = 64 → _root_.Doppio.Soundness.{w} _root_.Doppio.binary 0x"


def environment(reg, mode="start fresh=0", rehearsal="no", marker=True, **k):
    return (("SYNTHETIC fixture of amendment 002\n" if marker else "2026-12-31T00:00:00Z\n") + f"harness commit {k.get('commit', COMMIT)}\nscript {k.get('script', reg['pins']['replay_script'])}\n"
            f"mode {mode} threads=32 workers=8 hours=10.5 rehearsal={rehearsal}\nboot 00000000-0000-0000-0000-000000000000\n")


def log(reg, digest=None):
    p, a = reg["pins"], ingest.AXIOMS; d = digest or p["binary"]
    return "\n".join([
        f"check: 1 binary: checker/bin/doppio has the sha256 {p['binary']}",
        f"check: 2 build: lake build Doppio, from nothing: 9000 s, 11000 jobs; no warning of a sorry; Lean (version 4.37.0, x86_64-unknown-linux-gnu, commit {p['lean_commit']}, Release)",
        f"check: 2 build: con-leche is https://github.com/leanprover/con-leche at {p['con_leche_commit']}", f"check: 2 build: Kraken is https://github.com/AeneasVerif/kraken at {p['kraken_commit']}",
        f"check: 3 statement: Doppio.sound : {STATEMENT}{d}", "check: 3 statement: as Lean reads it:", "    Doppio.sound : ...", "check: 3 statement: the files of this repository that it is read with, for you to read:", "    Doppio.Headline.File",
        f"check: 3 statement: axioms: {a}", "check: 3 statement: the additional theorem Doppio.safe : _root_.System.Platform.numBits = 64 → _root_.Doppio.Safety _root_.Doppio.binary", "check: 3 statement: as Lean reads it:", f"check: 3 statement: axioms: {a}",
        f"check: 4 export: Doppio.sound, Doppio.safe and everything they rest on: {N} declarations, {SIZE} bytes, sha256 {EXPORT}, 780 s; axioms: {a}",
        "check: 5 con-leche: started; this script sets it no time limit. No answer for very long, or an abort: run again with --incremental --jobs=1",
        f"check: 5 con-leche: 'con-leche: accepted {N} declarations (--verified)', exit 0, 900 s",
        "check: 6 comparison: the theorem of the export has the statement of step 3, over the same definitions (both theorems), 900 s",
        "check: 7 doppio: checker/bin/doppio <export> : 'verdict 0', exit 0, 360 s, one thread", "check: 8 Lean kernel on the export: exit 0, 2400 s",
        "check: 14000 s in all; the logs and the export are in /w/check-1-1", ingest.CHECKED]) + "\n"


def inventory(reg, **k):
    return json.dumps({"sha256": EXPORT, "bytes": SIZE, "format": "3.1.0", "lean": {"version": "4.37.0"}, "records": N, "kinds": {}, "axioms": reg["axioms"], "targets_found": sorted(reg["targets"]), "targets_missing": [], "prelude_missing": [], **k})


def sealed(reg, export=EXPORT): return json.dumps({"native_status_0": True, "study": "PASS", "run": {"native": 0, "exe_sha256": reg["pins"]["binary"], "input_sha256": export, "stdout": "verdict 0\n"}})
def gate(g, s="PASS", n=1, text="a text"): return f"{g}\t{s}\t{text}\tattempt {n}\n"
ORDER = ("A5", "A4", "A6f", "A6d", "A4-doppio-self-check", "UPSTREAM")
def each(reg, n, **k): return {f"attempt-{n}/environment.txt": environment(reg, **k), f"attempt-{n}/run.log": "log\n", f"attempt-{n}/usage.txt": "1 1 1\n", f"attempt-{n}/allocation-check.json": "{}", f"attempt-{n}/allocation-check.log": "{}\n"}


def stages(reg, b=1, v=None, s=None):
    """The files of the build in attempt b, of the inventory and what follows in attempt v."""
    v = v or b; lean = lambda t: f"Doppio.{t} : ...\n'Doppio.{t}' depends on axioms: [propext,\n Classical.choice,\n Quot.sound]\n"
    return {f"attempt-{b}/check-1.log": log(reg), f"attempt-{b}/check.exit": "try 1 exit 0 ended by itself after 14000 s\n", f"attempt-{b}/statement-as-read-1.txt": "check: 3 statement: as Lean reads it:\n",
            **{f"attempt-{b}/check-1/{n}": t for n, t in {"build.log": "Build completed successfully (11000 jobs).\n", "statement.log": "x\n", "theorem.log": lean("sound"), "statementAlso.log": "x\n", "theoremAlso.log": lean("safe"),
               "con-leche.log": f"con-leche: accepted {N} declarations (--verified)\n", "comparison.log": "con-leche: theorem Doppio.sound justified by the solution\ncon-leche: theorem Doppio.safe justified by the solution\n",
               "doppio.log": "verdict 0\n", "doppio.status": "0 360\n", "leanchecker.log": "", "export.count": f"{N} yes {ingest.AXIOMS}\n"}.items()},
            f"attempt-{v}/export-inventory.json": inventory(reg), f"attempt-{v}/inventory.log": "x\n", f"attempt-{v}/A6f-bytes-layer.log": "bytes-layer: PASS\n", f"attempt-{v}/A6d-forms.log": "forms: PASS\n", f"attempt-{v}/doppio-sealed.json": sealed(reg)}


class Fixture:
    def __init__(self, reg):
        self.reg = reg; self.gates = [gate(g) for g in ORDER]; self.operator = OPERATOR; self.name = "replay-06-final.tar.gz"; self.seal = {}; self.extra = []; self.manifest = None; self.after = None
        self.files = {**each(reg, 1), "attempt-1/lean-tools.sha256": "x\n", "attempt-1/binutils-build.log": "x\n", **stages(reg)}
        self.pin = {"approved_commit": COMMIT, "trees": ingest.trees_of(os.path.dirname(os.path.abspath(__file__)), COMMIT)}; self.fixture = True; self.drop = []

    def sub(self, name, old, new):
        t = self.files[name]; assert t.count(old) >= 1, (name, old); i = t.rindex(old); self.files[name] = t[:i] + new + t[i + len(old):]; return self

    def set_gate(self, g, s, text="a text", n=1):
        i = max(k for k, r in enumerate(self.gates) if r.startswith(g + "\t")); self.gates[i] = gate(g, s, n, text); return self

    def write(self, path):
        """Writes the archive; returns the keyword arguments for dopv.assess."""
        f = {n: enc(t) for n, t in {"gates.tsv": "".join(self.gates), **self.files}.items() if n not in self.drop}
        man = "".join(f"{sha(b)}  ./{n}\n" for n, b in sorted(f.items()))
        if self.manifest: man = self.manifest(man)
        if self.after: self.after(f)
        buf = io.BytesIO()
        with tarfile.open(fileobj=buf, mode="w:gz") as t:
            for n, b in [*f.items(), ("MANIFEST.sha256", man.encode())]:
                i = tarfile.TarInfo("evidence/" + n); i.size = len(b); t.addfile(i, io.BytesIO(b))
            for i in self.extra: t.addfile(i)
        raw = buf.getvalue(); open(path, "xb").write(raw)
        row = {"name": self.name, "archive": sha(raw), "manifest": sha(man.encode()), "files": man.count("\n"), **self.seal}
        return {"archive": path, "seal": f"{row['name']}\t{row['archive']}\t{row['manifest']}\t{row['files']}\n", "operator": self.operator, "pin": self.pin, "fixture": self.fixture}


def variants(reg, required):
    """(control, case, check that must fire or None, Fixture): one defect each, put into the complete fixture."""
    out = []; A = "attempt-1/"; C = A + "check-1.log"
    def add(id, check, f, case=""): out.append((id, case, check, f))
    def new(change=None): f = Fixture(reg); change and change(f); return f
    add("P18", "K-KERNEL", new(lambda f: f.sub(C, "on the export: exit 0", "on the export: exit 1")))
    add("P19", "K-KERNEL-LINE", new(lambda f: f.sub(C, "check: 8 Lean kernel on the export: exit 0, 2400 s\n", "")))
    def p20(f):
        f.files.update(each(reg, 2, mode="resume fresh=1")); f.files.update(stages(reg, 2)); f.files[A + "check-1.log"] = "check: 8 the Lean kernel REJECTS the export\nFAILED\n"
        f.gates = [gate("A5", "DEVIATION"), gate("A4", "DEVIATION"), gate("UPSTREAM")] + [gate(g, n=2) for g in ORDER]
    add("P20", "K-EARLIER", new(p20))
    def two(f, mode="resume fresh=0"):
        f.files = {**each(reg, 1), "attempt-1/lean-tools.sha256": "x\n", "attempt-1/binutils-build.log": "x\n", **each(reg, 2, mode=mode), **stages(reg, 1, 2)}
        f.gates = [gate("A5"), gate("UPSTREAM")] + [gate(g, n=2) for g in ORDER[1:]]
    for n in required: add("P17", "K-FILES", new(lambda f: ((two(f) if n.endswith("/environment.txt") else None), f.drop.append(n))), n)     # the marker stands in the other attempt's record
    def p21(f): two(f); f.gates.pop()
    add("P21", "K-UPSTREAM", new(p21)); add("P22", "K-EXPORT", new(lambda f: f.files.update({A + "export-inventory.json": inventory(reg, sha256="6b" * 32)})))
    add("P23", "K-A6F", new(lambda f: f.set_gate("A6f", "DEVIATION")), "A6f"); add("P23", "K-SELF", new(lambda f: f.set_gate("A4-doppio-self-check", "DEVIATION")), "A4-doppio-self-check")
    add("P24", "K-GATES", new(lambda f: f.set_gate("A6d", "GARBAGE"))); add("P25", "V-ENV", new(lambda f: f.sub(A + "environment.txt", "mode start fresh=0 threads=32 workers=8 hours=10.5 rehearsal=no\n", "")))
    add("P26", "K-MISSING", new(lambda f: f.files.update({A + "export-inventory.json": inventory(reg, targets_missing=["Doppio.safe"])})))
    add("P27", "I-GRAMMAR", new(lambda f: (setattr(f, "manifest", lambda m: "0" * 64 + "  ./gates.tsv\n" + m))))
    add("P28", "K-A4-FAIL", new(lambda f: f.set_gate("A4", "DEVIATION", "FAILED\x0cA4\tPASS\ta text")))
    add("P29", "V-COMMIT", new(lambda f: f.files.update({A + "environment.txt": environment(reg, commit="0" * 40)}))); add("P30", "K-SHAPE", new(lambda f: f.files.update({A + "export-inventory.json": "[]"})))
    add("P31", None, new(two))
    for k, c, v in (("archive", "I-DIGEST", "0" * 64), ("manifest", "I-MANIFEST", "0" * 64), ("files", "I-COUNT", 5)): add("P32", c, new(lambda f: f.seal.update({k: v})), k)
    add("P33", "V-FINAL", new(lambda f: setattr(f, "name", "replay-05-A6d.tar.gz"))); add("P34", "V-MARKER", new(lambda f: setattr(f, "fixture", False)))
    link = tarfile.TarInfo("evidence/link"); link.type = tarfile.SYMTYPE; link.linkname = "gates.tsv"
    add("S01", "I-ENTRY", new(lambda f: f.extra.append(link))); add("S02", "I-LISTING", new(lambda f: setattr(f, "after", lambda d: d.update({"attempt-1/extra.txt": b"x"}))))
    add("S03", "I-FILE", new(lambda f: setattr(f, "after", lambda d: d.update({A + "run.log": b"changed\n"}))))
    add("S04", "V-REHEARSAL", new(lambda f: f.files.update({A + "environment.txt": environment(reg, rehearsal="/home/x/tree")}))); add("S05", "V-SCRIPT", new(lambda f: f.files.update({A + "environment.txt": environment(reg, script="0" * 64)})))
    def s06(f): c = reg["pins"]["doppio_commit"]; f.pin["approved_commit"] = c; f.files[A + "environment.txt"] = environment(reg, commit=c)
    add("S06", "V-TREES", new(s06)); add("S07", "V-OPERATOR", new(lambda f: setattr(f, "operator", " "))); add("S08", "V-MARKER", new(lambda f: f.files.update({A + "environment.txt": environment(reg, marker=False)})))
    add("S09", "K-BUILD", new(lambda f: two(f, "resume fresh=1"))); add("S10", "K-A4", new(lambda f: f.set_gate("A4", "RESUMED"))); add("S11", "K-A5", new(lambda f: f.set_gate("A5", "NOT_RUN"))); add("S12", "K-A5-FAIL", new(lambda f: f.set_gate("A5", "DEVIATION")))
    add("S13", "K-EXIT", new(lambda f: f.sub(A + "check.exit", "exit 0", "exit 3"))); add("S14", "K-CHECKED", new(lambda f: f.sub(C, ingest.CHECKED + "\n", "")))
    for i, o, w in ((1, f"has the sha256 {reg['pins']['binary']}", "has the sha256 " + "0" * 64), (2, "from nothing: 9000", "from compiled files that were here: 9000"), (3, f"check: 3 statement: axioms: {ingest.AXIOMS}\n", ""), (4, "check: 4 export:", "check: export:"),
                    (5, "exit 0, 900 s", "exit 2, 900 s"), (6, "the theorem of the export has the statement", "con-leche does not find the statement"), (7, "'verdict 0', exit 0", "'verdict 3', exit 3")): add(f"S{14 + i}", f"K-STEP{i}", new(lambda f: f.sub(C, o, w)))
    add("S22", "K-RAW-LEAN", new(lambda f: f.sub(A + "check-1/theoremAlso.log", "Quot.sound]", "Quot.sound,\n sorryAx]"))); add("S23", "K-RAW-CONLECHE", new(lambda f: f.sub(A + "check-1/con-leche.log", str(N), str(N - 1))))
    add("S24", "K-RAW-COMPARE", new(lambda f: f.sub(A + "check-1/comparison.log", "con-leche: theorem Doppio.safe justified by the solution\n", ""))); add("S25", "K-RAW-DOPPIO", new(lambda f: f.sub(A + "check-1/doppio.log", "verdict 0", "verdict 3")))
    add("S26", "K-AXIOMS", new(lambda f: f.files.update({A + "export-inventory.json": inventory(reg, axioms=reg["axioms"] + ["sorryAx"])}))); add("S27", "K-TARGETS", new(lambda f: f.files.update({A + "export-inventory.json": inventory(reg, targets_found=["Doppio.safe"])})))
    add("S28", "K-COUNTS", new(lambda f: f.files.update({A + "export-inventory.json": inventory(reg, records=N - 1)}))); add("S29", "K-SELF-EXPORT", new(lambda f: f.files.update({A + "doppio-sealed.json": sealed(reg, "6b" * 32)})))
    add("S30", None, new(lambda f: (f.drop.append(A + "doppio-sealed.json"), f.gates.__setitem__(4, gate("A4-doppio-self-check", "NOT_RUN"))))); add("S31", None, new(lambda f: f.files.update({A + "export-inventory.json": inventory(reg, prelude_missing=["Empty"])})))
    def s32(f): f.fixture = False; f.files[A + "environment.txt"] = environment(reg, marker=False); f.pin = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "replay-pin.json")))
    add("S32", "V-COMMIT", new(s32))
    # Written during implementation, beyond the registered controls: one for each part of a joined condition, and for what cannot be judged.
    add("X01", "I-GRAMMAR", new(lambda f: (setattr(f, "manifest", lambda m: m + "an odd line\n"), f.seal.update(files=len(f.files) + 1)))); up = tarfile.TarInfo("evidence/../outside"); up.type = tarfile.DIRTYPE; add("X02", "I-ENTRY", new(lambda f: f.extra.append(up)))
    dup = tarfile.TarInfo("evidence/attempt-1/check-1/leanchecker.log"); add("X03", "I-ENTRY", new(lambda f: f.extra.append(dup)))
    other = tarfile.TarInfo("elsewhere/"); other.type = tarfile.DIRTYPE; add("X04", "I-ENTRY", new(lambda f: f.extra.append(other)))
    def x05(f): two(f); f.gates[1] = gate("UPSTREAM", "DEVIATION")
    add("X05", "K-UPSTREAM", new(x05))
    def x06(f):
        f.files = {**each(reg, 1), "attempt-1/lean-tools.sha256": "x\n", "attempt-1/binutils-build.log": "x\n", **each(reg, 2), **stages(reg, 2, 1)}; f.gates = [gate("A4"), gate("UPSTREAM")] + [gate(g, n=2) for g in ORDER if g != "A4"]
    add("X06", "K-BUILD", new(x06)); p = reg["pins"]
    add("X07", "K-STEP2", new(lambda f: f.sub(C, p["con_leche_commit"], "0" * 40))); add("X08", "K-STEP2", new(lambda f: f.sub(C, p["kraken_commit"], "0" * 40)))
    add("X09", "K-RAW-DOPPIO", new(lambda f: f.files.update({A + "check-1/doppio.status": "3 360\n"})))
    def x10(f): j = json.loads(sealed(reg)); j["run"]["exe_sha256"] = "0" * 64; f.files[A + "doppio-sealed.json"] = json.dumps(j)
    add("X10", "K-SELF-EXPORT", new(x10)); add("X11", "K-STEP7", new(lambda f: f.sub(C, "check: 7 doppio:", "check: 7 doppio: checker/bin/doppio <export> : 'verdict 0', exit 0, 360 s, one thread\ncheck: 7 doppio:")), "the line stands twice")
    def x12(f): f.files[C] = f.files[C].replace(f"check: 3 statement: axioms: {ingest.AXIOMS}", f"check: 3 statement: axioms: {ingest.AXIOMS} sorryAx", 1)
    add("X18", "K-STEP3", new(x12)); add("X19", "K-RAW-LEAN", new(lambda f: f.files.update({A + "check-1/theorem.log": "no such line\n"})))
    out.append(("X17", "the form of real output of check.sh", None, real(reg)))
    return out


def real(reg):
    """The fixture with the log and the raw files of a real run of check.sh on upstream's small project, under Doppio's names."""
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "real-format"); f = Fixture(reg); t = {n: open(os.path.join(here, n)).read().replace("Good.sound", "Doppio.sound").replace("Good.classical", "Doppio.safe") for n in os.listdir(here) if n != "README.md"}
    x = t.pop("check-1.log"); con = f"check: 2 build: con-leche is https://github.com/leanprover/con-leche at {reg['pins']['con_leche_commit']}\n"; assert con in x and "lake build Good, from compiled files that were here" in x
    x = x.replace("lake build Good, from compiled files that were here", "lake build Doppio, from nothing").replace("built from compiled files that were here", "built from nothing").replace(con, con + f"check: 2 build: Kraken is https://github.com/AeneasVerif/kraken at {reg['pins']['kraken_commit']}\n")
    x = x.replace("check: 3 statement: Doppio.sound : Def.About 0x", f"check: 3 statement: Doppio.sound : {STATEMENT}"); f.files["attempt-1/check-1.log"] = x; f.files.update({"attempt-1/check-1/" + n: v for n, v in t.items()})
    export = x.split("bytes, sha256 ")[1][:64]; f.files["attempt-1/export-inventory.json"] = inventory(reg, sha256=export, bytes=182374, records=110); f.files["attempt-1/doppio-sealed.json"] = sealed(reg, export); return f
