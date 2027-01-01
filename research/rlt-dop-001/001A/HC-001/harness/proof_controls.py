#!/usr/bin/env python3
"""proof_controls.py --evidence EV --out NEW [--mutants]     the proof controls of amendment 002, on complete synthetic fixtures

Each control: the registered result, and for a negative one exactly the one registered check. With --mutants also HC-A7: every check of ingest.py
is switched off in a copy, and so is each part of a check that joins several conditions with `and`; the copy must then give PROOF PASS on at least
one control of that check. Writes controls.jsonl and mutants.jsonl. Exit 0: all as registered and no mutant survives. 1: otherwise."""
import argparse, ast, importlib.util, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dopv, fixture, ingest


def run(ev, out):
    spec = json.load(open(dopv.TOP + "/amendment-002/controls.json")); want = {c["id"]: c for c in spec["controls"] if c["group"] == "proof"}; rows, args, ok_all, seen = [], [], True, set()
    for k, (id, case, check, f) in enumerate(fixture.variants(dopv.REG, spec["required_files"])):
        kw = f.write(f"{out}/synthetic-{k:02}.tar.gz"); r = dopv.assess(ev, **kw); c = {x: r["categories"][x]["result"] for x in ("PROOF", "CORRESPONDENCE")}; w = want.get(id) or {"expect": dict.fromkeys(("PROOF", "CORRESPONDENCE"), "INCONCLUSIVE" if check else "PASS"), "check": check}; fired = r["replay_archive"]["findings"]
        reg = w["check"] if isinstance(w["check"], list) else [w["check"]]; ok = c == w["expect"] and fired == ([check] if check else []) and check in reg and r["evidence_class"] == ("SYNTHETIC-FIXTURE" if f.fixture else "REPLAY-ARCHIVE")
        ok_all &= ok; seen |= {id} & set(want); args.append((check, kw)); rows.append({"id": id, "registered": id in want, "case": case, "ok": ok, "expected": w["expect"], "observed": c, "check": check, "fired": fired, "integrity": r["replay_archive"]["integrity"][0], "provenance": r["replay_archive"]["provenance"][0]})
        if not ok: print("DEVIATION", id, case, c, fired)
    good = fixture.Fixture(dopv.REG).write(f"{out}/synthetic-good.tar.gz"); raw = open(good["archive"], "rb").read()          # what cannot be judged at all gives INCONCLUSIVE
    def broken(name, data, **k): p = f"{out}/{name}"; open(p, "xb").write(data); return {**good, "archive": p, "seal": good["seal"].replace(ingest.sha(raw), ingest.sha(data)), **k}
    for id, what, kw in (("X12", "a truncated archive", broken("cut.tar.gz", raw[:len(raw) // 2])), ("X13", "no gzip file", broken("text.tar.gz", b"PASS\n")), ("X14", "no seal row", {**good, "seal": None}), ("X15", "a pin of another shape: the program stops inside", {**good, "pin": ["x"]}), ("X16", "the archive is absent", {**good, "archive": out + "/none"})):
        r = dopv.assess(ev, **kw); c = {x: r["categories"][x]["result"] for x in ("PROOF", "CORRESPONDENCE")}; ok = set(c.values()) == {"INCONCLUSIVE"} and r["replay_archive"]["integrity"][0] != "PASS"; ok_all &= ok
        rows.append({"id": id, "registered": False, "case": what, "ok": ok, "observed": c, "fired": r["replay_archive"]["findings"]})
        if not ok: print("DEVIATION", id, what, c)
    if seen != set(want): ok_all = False; print("without a run:", sorted(set(want) - seen))
    open(out + "/controls.jsonl", "x").writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows); return ok_all, rows, args


def load(source, path):
    open(path, "x").write(source); s = importlib.util.spec_from_file_location("mutant_" + re.sub(r"\W", "_", os.path.basename(path)), path); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


def mutants(source):
    """(name, check, changed source): one per check, and one per part of a joined condition."""
    tree = ast.parse(source); off = "\ndef quiet(id, ok, result, reason): return bool(ok)\n"; calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and getattr(n.func, "id", None) == "need"]
    offs = [0]
    for line in source.encode().split(b"\n"): offs.append(offs[-1] + len(line) + 1)
    at = lambda n: (offs[n.lineno - 1] + n.col_offset, offs[n.end_lineno - 1] + n.end_col_offset); raw = source.encode()
    for id in dict.fromkeys(c.args[0].value for c in calls): yield id, id, re.sub(r'need\("' + re.escape(id) + '"', f'quiet("{id}"', source) + off
    for c in calls:
        b = c.args[1]
        if isinstance(b, ast.BoolOp) and isinstance(b.op, ast.And):
            for k, v in enumerate(b.values): s, e = at(v); yield f"{c.args[0].value}/part {k + 1}: {ast.unparse(v)[:70]}", c.args[0].value, (raw[:s] + b"True" + raw[e:]).decode()


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--evidence", required=True); ap.add_argument("--out", required=True); ap.add_argument("--mutants", action="store_true"); a = ap.parse_args(); os.mkdir(a.out)
    ok, rows, args = run(a.evidence, a.out); print(f"proof controls: {sum(r['ok'] for r in rows)} of {len(rows)} runs as registered, {len({r['id'] for r in rows if r['registered']})} registered controls and {len({r['id'] for r in rows if not r['registered']})} more")
    if a.mutants:
        src = open(ingest.__file__).read(); original = dopv.ingest; res = []
        for k, (name, check, text) in enumerate(mutants(src)):
            try:
                dopv.ingest = load(text, f"{a.out}/mutant{k}.py"); killed = [i for i, (c, kw) in enumerate(args) if c and dopv.assess(a.evidence, **kw)["categories"]["PROOF"]["result"] == "PASS"]
            finally: dopv.ingest = original
            res.append({"mutant": name, "check": check, "false_pass_on": [rows[i]["id"] + (" " + rows[i]["case"] if rows[i]["case"] else "") for i in killed][:6], "killed": any(args[i][0] == check for i in killed), "only_own_controls": all(args[i][0] == check for i in killed)})
            os.remove(f"{a.out}/mutant{k}.py")
        open(a.out + "/mutants.jsonl", "x").writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in res); left = [r["mutant"] for r in res if not r["killed"]]; stray = [r["mutant"] for r in res if not r["only_own_controls"]]
        print(f"mutants: {len(res) - len(left)} of {len(res)} killed; survivors: {left}; stray: {stray}"); ok &= not left and not stray
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
