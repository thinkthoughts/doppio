#!/usr/bin/env python3
"""replay_check.py inventory <export.ndjson> <out.json> [target ...]
   replay_check.py doppio <doppio> <export.ndjson> <out.json> <seconds> [target ...]

inventory: reads a large export line by line with a parser of its own: digest, counts, axioms, targets, format.
doppio:    runs the pinned Doppio on a sealed copy of the export and judges it by the study's rules (REVIEW-ADDENDUM-001).
"""
import hashlib, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "harness"))
import rlt_run
PIN = "ad803a392c206e5ace44983dac0fac5e2b6b59371b280e47b41e69c58fa17bfa"


def inventory(path, targets):
    names, kinds, axioms, found, h = {0: ""}, dict.fromkeys(rlt_run.KINDS, 0), [], set(), hashlib.sha256()
    prelude, meta, size = set(), None, 0
    with open(path, "rb") as f:
        for k, raw in enumerate(f):
            h.update(raw)
            size += len(raw)
            head = raw[:14]
            if k and (b'"ie"' in raw[-24:] or b'"il"' in raw[-24:] or head.startswith((b'{"ie"', b'{"il"'))):
                continue                                   # expression and level entries: no names of declarations
            r = json.loads(raw)
            if "meta" in r:
                if k:
                    raise ValueError(f"line {k + 1}: header after the first line")
                meta = r["meta"]
            elif "in" in r:
                p = r["str"] if "str" in r else r["num"]
                names[r["in"]] = (names[p["pre"]] + "." if p["pre"] else "") + (p["str"] if "str" in r else str(p["i"]))
            elif kind := next((x for x in rlt_run.KINDS if x in r), None):
                kinds[kind] += 1
                d = r[kind]
                ms = [names[x["name"]] for g in ("types", "ctors", "recs") for x in d[g]] if kind == "inductive" else [names[d["name"]]]
                if kind == "axiom":
                    axioms += ms
                found |= set(ms) & set(targets)
                prelude |= set(ms) & set(rlt_run.PRELUDE)
            elif not ("ie" in r or "il" in r):
                raise ValueError(f"line {k + 1}: unknown record")
    if meta is None:
        raise ValueError("no header")
    return {"sha256": h.hexdigest(), "bytes": size, "format": meta["format"]["version"], "lean": meta["lean"], "records": sum(kinds.values()),
            "kinds": kinds, "axioms": sorted(axioms), "targets_found": sorted(found), "targets_missing": sorted(set(targets) - found),
            "prelude_missing": sorted(set(rlt_run.PRELUDE) - prelude)}


def main():
    if sys.argv[1] == "inventory":
        path, out, targets = sys.argv[2], sys.argv[3], sys.argv[4:]
        res = inventory(path, targets)
        ok = not res["targets_missing"] and res["axioms"] == ["Classical.choice", "Quot.sound", "propext"]
    else:
        exe, path, out, seconds, targets = sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]), sys.argv[6:]
        inv = inventory(path, targets)
        rec = rlt_run.execute("doppio", exe, path, seconds)
        rec["roster"] = {**{k: inv[k] for k in ("records", "kinds", "format", "prelude_missing")}, "members": inv["targets_found"]}
        res = {**rlt_run.judge(rec, PIN, inv["sha256"], targets), "run": rec}
        ok = res["study"] == "PASS"
    with open(out, "x") as f:
        json.dump(res, f, indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != "run"}, indent=1))
    sys.exit(0 if ok else 1)


main()
