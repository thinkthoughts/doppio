#!/usr/bin/env python3
"""selftest.py --evidence EV --src TREE --tools DIR --doppio F --con-leche F --root NAME=DIR... --rehearsal ARCHIVE --out NEW

The controls of registration.json in the groups build, proof, agreement, evidence and measurement. EV is a sealed, complete run of dopv.py.
Each control changes a copy of the evidence, or makes real runs under changed conditions, and compares the results with the registered ones.
One JSON line per control in <out>/selftest.jsonl. Exit 0: all as registered. 1: one is not."""
import argparse, copy, gzip, io, json, os, re, shutil, subprocess, sys, tarfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dopv
from dopv import PINS, REG, sha
ap = argparse.ArgumentParser()
for x in ("evidence", "src", "tools", "doppio", "con-leche", "rehearsal", "out"): ap.add_argument("--" + x, required=True)
ap.add_argument("--root", action="append", default=[]); a = ap.parse_args(); roots = dict(x.split("=", 1) for x in a.root); os.mkdir(a.out); O = os.path.abspath(a.out)
SPEC = {c["id"]: c for c in REG["controls"] + json.load(open(dopv.TOP + "/amendment-001.json"))["controls"] if not c["group"].startswith("DOP-")}; done, bad = set(), 0
out = open(O + "/selftest.jsonl", "x"); ROWS = {r["id"]: r for r in dopv.corpus()[1]}; k = 0


def keep(id, got, note=""):
    global bad
    want = SPEC[id]["expect"]; res = {c: v["result"] for c, v in got["categories"].items()} if "categories" in got else {}
    seen = {**res, **{x: got[x] for x in ("exit", "class") if x in got}}
    ok = got["unchanged"] if isinstance(want, str) else all(seen.get(x) == v for x, v in want.items()); bad += not ok; assert id not in done; done.add(id)
    reasons = {c: v["reasons"][:2] for c, v in got.get("categories", {}).items() if v["reasons"]}
    out.write(json.dumps({"id": id, "ok": ok, "situation": SPEC[id]["situation"], "expected": want, "observed": seen or {"unchanged": got.get("unchanged")}, "reasons": reasons, "note": note}, ensure_ascii=False) + "\n"); out.flush()
    print(("ok        " if ok else "DEVIATION ") + id, "" if ok else f"expected {want}, observed {seen}", flush=True)


def ev_copy(change=None, reseal=True, only=None):
    global k; k += 1; d = f"{O}/ev{k}"; shutil.copytree(a.evidence, d)
    if only is not None:
        for n in dopv.listing(d):
            if n.split("/")[0] not in only: os.remove(d + "/" + n)
    if change: change(d)
    if reseal: dopv.seal(d)
    return d


def rows_of(d): return [json.loads(x) for x in open(d + "/agreement.jsonl")]
def put(d, rows): open(d + "/agreement.jsonl", "w").writelines(json.dumps(r) + "\n" for r in rows)
def rows_changed(f):
    def g(d): r = rows_of(d); r2 = f(r); put(d, r if r2 is None else r2)
    return g
def flip_exe(rows):
    for r in rows: r["doppio"]["exe_sha256"] = FLIPPED


# ---- build
flipped = O + "/doppio-flipped"; b = bytearray(open(a.doppio, "rb").read()); b[-1] ^= 1; open(flipped, "xb").write(b); FLIPPED = sha(bytes(b))
keep("B1", dopv.assess(ev_copy()))
def altered(edit, tag):
    """A copy of the pinned source with one assembly file edited and the manifest renewed, rebuilt five times."""
    t = f"{O}/src-{tag}"; shutil.copytree(a.src, t); asm = t + "/checker/asm"; m = open(asm + "/MANIFEST").read(); name = m.split("\n")[0].split()[1]
    p = asm + "/" + name; old = open(p).read(); new = edit(old); assert new != old; open(p, "w").write(new)
    open(asm + "/MANIFEST", "w").write(m.replace(sha(old.encode()), sha(new.encode()))); e = f"{O}/build-{tag}"; dopv.rebuild(t, a.tools, e); return e, name
def with_build(e):
    def g(d): shutil.rmtree(d + "/build-logs"); os.remove(d + "/build.json"); shutil.copytree(e + "/build-logs", d + "/build-logs"); shutil.copy(e + "/build.json", d)
    return g
def swap_moves(s):                       # two neighbouring register saves exchanged: allowed forms, other bytes
    x, y = "    movq %rbx, 8(%r11)\n", "    movq %rbp, 16(%r11)\n"; assert x + y in s; return s.replace(x + y, y + x, 1)
e, n = altered(swap_moves, "B2"); keep("B2", dopv.assess(ev_copy(with_build(e))), f"two register saves exchanged in {n}")
e, n = altered(lambda s: s + "\n\tnosuchinstruction %rax\n", "B3"); keep("B3", dopv.assess(ev_copy(with_build(e))), n)
part = O + "/tools-without-as"; os.mkdir(part); [os.symlink(os.path.join(os.path.abspath(a.tools), t), f"{part}/{t}") for t in ("ld", "objcopy")]
dopv.rebuild(a.src, part, O + "/build-B4"); keep("B4", dopv.assess(ev_copy(with_build(O + "/build-B4"))))
def drop_row(d): j = json.load(open(d + "/build.json")); j["rows"].pop(2); open(d + "/build.json", "w").write(json.dumps(j))
keep("B5", dopv.assess(ev_copy(drop_row)))
def other_file(d): j = json.load(open(d + "/build.json")); j["committed_binary"] = FLIPPED; open(d + "/build.json", "w").write(json.dumps(j))
keep("B7", dopv.assess(ev_copy(other_file)))
one = ROWS["frozen:P07"]; r = dopv.one("doppio", flipped, dopv.locate(one, roots), 60)      # a real run of the changed file: its digest is what counts
keep("B6", dopv.assess(ev_copy(rows_changed(flip_exe))), f"a real run of the changed file gave {r['native']} under digest {r.get('exe_sha256', '')[:12]}; that digest was put into all rows")

# ---- proof: a synthetic archive in the form that the registered replay.sh writes. It is made here, used here and is no evidence.
def replay(gates=None, inv=None, log=None, script=PINS["replay_script"], digest=PINS["binary"], tamper=False):
    g = {"A4": "PASS", "A5": "PASS", "A6f": "PASS", "A6d": "PASS", "UPSTREAM": "PASS", **(gates or {})}
    text = f"check: 2 build: x\ncheck: 3 statement: Doppio.sound : {dopv.STATEMENT}{digest}\ncheck: 3 statement: as Lean reads it:\nCHECKED: Doppio.sound, and the additional theorem Doppio.safe (built from nothing; axioms Classical.choice Quot.sound propext; SYNTHETIC)\n"
    f = {"gates.tsv": "".join(f"{x}\t{s}\tSYNTHETIC\tattempt 1\n" for x, s in g.items()), "attempt-1/environment.txt": f"SYNTHETIC\nscript {script}\nmode start fresh=0 rehearsal=no\n",
         "attempt-1/export-inventory.json": json.dumps({"axioms": REG["axioms"], "targets_found": REG["targets"], **(inv or {})}), "attempt-1/check-1.log": text if log is None else log}
    man = "".join(f"{sha(v.encode())}  ./{n}\n" for n, v in f.items())
    if tamper: f["attempt-1/export-inventory.json"] += " "
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as t:
        for n, v in {**f, "MANIFEST.sha256": man}.items():
            i = tarfile.TarInfo("evidence/" + n); i.size = len(v.encode()); t.addfile(i, io.BytesIO(v.encode()))
    global k; k += 1; p = f"{O}/synthetic-{k}.tar.gz"; open(p, "xb").write(buf.getvalue()); return p, sha(buf.getvalue())
full = ev_copy(); A = lambda ev, r: dopv.assess(ev, *r)
keep("P1", dopv.assess(full)); keep("P2", A(full, (a.rehearsal, sha(open(a.rehearsal, "rb").read()))), "the archive of a rehearsal by the registered replay.sh")
keep("P3", A(full, replay())); keep("P4", A(full, (replay()[0], "0" * 64))); keep("P5", A(full, replay(tamper=True)))
keep("P6", A(full, replay({"A4": "RESUMED"}))); keep("P7", A(full, replay({"A4": "DEVIATION"}))); keep("P8", A(full, replay(inv={"axioms": REG["axioms"] + ["sorryAx"]})))
keep("P9", A(full, replay(inv={"targets_found": ["Doppio.safe"]}))); keep("P10", A(full, replay(log="check: 2 build: started\n"))); keep("P11", A(full, replay(digest=FLIPPED)))
keep("P12", A(ev_copy(rows_changed(flip_exe)), replay())); keep("P13", A(full, replay(script="0" * 64))); keep("P15", A(full, replay({"A5": "DEVIATION"}))); keep("P16", A(full, replay({"A5": "NOT_RUN"})))
keep("P14", A(full, replay({"A4": "NOT_RUN", "A4-doppio-self-check": "PASS"})))

# ---- agreement: stand-in programs really run, sealed. The stand-in's digest is then replaced by the registered one, to see how a
#      registered executable that behaved like this would be judged. The status, the output and all else are as observed.
def stub(name, text):
    p = f"{O}/{name}.sh"; open(p, "x").write("#!/bin/sh\n" + text + "\n"); os.chmod(p, 0o755); return p
def ran(engine, id, prog, seconds=20, as_pinned=True, **kw):
    r = dopv.one(engine, prog, dopv.locate(ROWS[id], roots), seconds, **kw)
    if as_pinned and "exe_sha256" in r: r["exe_sha256"] = PINS["binary" if engine == "doppio" else "con_leche_executable"]
    return r
def case(cid, id, doppio=None, con=None, note="", input_row=None):
    d = ev_copy(); rows = rows_of(d); row = next(r for r in rows if r["id"] == id)
    if doppio: row["doppio"] = doppio
    if con: row["con-leche"] = con
    put(d, rows); dopv.seal(d); g = dopv.assess(d); g["class"] = g["rows"][id]["class"]; keep(cid, g, note + " " + g["rows"][id]["note"])
yes = stub("yes", 'echo "verdict 0"; exit 0'); good, wrong, dec = "frozen:P07", "frozen:N01", "frozen:U03"
case("G2", wrong, ran("doppio", wrong, yes)); case("G3", dec, ran("doppio", dec, yes))
case("G4", good, ran("doppio", good, stub("no", 'echo "verdict 1"; exit 1'))); segv = stub("segv", "kill -SEGV $$")
case("G5", good, ran("doppio", good, segv)); case("G6", good, ran("doppio", good, stub("slow", "sleep 30; echo verdict 0"), 1))
case("G7", good, ran("doppio", good, a.doppio, as_pinned=False, as_mib=4096)); case("G8", good, ran("doppio", good, O + "/no-such-file"))
case("G9", good, ran("doppio", good, stub("silent", "exit 0"))); case("G10", good, ran("doppio", good, segv), ran("con-leche", good, segv))
two = stub("two", 'echo "verdict 2"; exit 2'); ctwo = stub("ctwo", 'echo "con-leche: declined: stand-in" >&2; exit 2')
case("G11", good, ran("doppio", good, two), ran("con-leche", good, ctwo)); case("G12", good, ran("doppio", good, two))
case("G16", good, dopv.one("doppio", a.doppio, dopv.locate(ROWS["frozen:P01"], roots), 60)); case("G17", good, con=ran("con-leche", good, stub("ref", 'echo "con-leche: accepted 23 declarations (--verified)"'), as_pinned=False))
case("G19", good, con=ran("con-leche", good, stub("count", 'echo "con-leche: accepted 22 declarations (--verified)"')))
keep("G13", dopv.assess(ev_copy(rows_changed(lambda r: r[:-1])))); keep("G14", dopv.assess(ev_copy(rows_changed(lambda r: r + [r[0]]))))
keep("G15", dopv.assess(ev_copy(rows_changed(lambda r: r + [{**copy.deepcopy(r[0]), "id": "arena:good/unknown"}])))); keep("G18", dopv.assess(ev_copy(rows_changed(lambda r: []))))
alarm = ran("doppio", wrong, yes)
def edited(rows):
    for r in rows:
        if r["id"] == wrong: r["doppio"] = alarm; r["class"] = "AGREE_ACCEPT"; r["result"] = "PASS"
keep("G20", dopv.assess(ev_copy(rows_changed(edited)))); keep("G1", dopv.assess(full))

# ---- the evidence as a whole
def touch(d): open(d + "/build.json", "a").write(" ")
keep("E1", dopv.assess(ev_copy(touch, reseal=False), *replay())); keep("E2", dopv.assess(ev_copy(lambda d: os.remove(d + "/agreement-meta.json"), reseal=False)))
keep("E3", dopv.assess(ev_copy(lambda d: open(d + "/PASS", "w").write("PASS"), reseal=False)))
keep("E4-build", dopv.assess(ev_copy(only=("build.json", "build-logs")))); keep("E4-proof", A(ev_copy(only=("measurements.json",)), replay()))
keep("E4-agreement", dopv.assess(ev_copy(only=("agreement.jsonl", "agreement-meta.json")))); keep("E5", A(full, replay())); keep("E6", dopv.assess(full))
other = O + "/other-corpus.json"; open(other, "x").write(json.dumps({"rows": [ROWS[good]]})); keep("E7", dopv.assess(full, corpus_file=other))
x, y = (dopv.assess(d) for d in (full, ev_copy(lambda d: os.remove(d + "/measurements.json")))); keep("M1", {"unchanged": x["categories"] == y["categories"] and x["exit"] == y["exit"]})
keep("M2", dopv.assess(ev_copy(only=("measurements.json",))))
missing = set(SPEC) - done; print(f"selftest: {len(done) - bad} of {len(SPEC)} controls as registered" + (f"; without a test: {sorted(missing)}" if missing else "")); sys.exit(1 if bad or missing else 0)
