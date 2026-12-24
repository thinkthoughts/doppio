#!/usr/bin/env python3
"""derive_inputs.py <con-leche checkout at e3f386af> <folder with the Lean 4.37.0 exports> <001A folder>

Writes the derived input files and controls.json. Runs no checker. The same sources give the same bytes.
"""
import hashlib, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rlt_run import roster

cl, ex, top = sys.argv[1:4]
inp = os.path.join(top, "inputs")
sha = lambda b: hashlib.sha256(b).hexdigest()
read = lambda p: open(p, "rb").read()
controls = []


def ros(b):
    try:
        return roster(b)
    except (ValueError, KeyError, TypeError):
        return None


def add(id, cls, where, name, data, doppio, conleche, study, targets=None, note=""):
    r = ros(data)
    if targets is None:
        targets = [r["last"]] if r and r["last"] else []
        if targets == ["sorryAx"]:            # con-leche's model leaves this axiom out: take the last other member
            targets = [m for m in r["members"] if m != "sorryAx"][-1:]
    controls.append({"id": id, "class": cls, "source": where, "file": name, "sha256": sha(data), "bytes": len(data),
                     "targets": targets, "roster_records": r and r["records"], "format": r and r["format"],
                     "expect": {"doppio": doppio, "con-leche": conleche, "doppio_study": study}, "note": note})


def write(name, data):
    with open(os.path.join(inp, name), "wb") as f:
        f.write(data)
    return data


soft = lambda s: {"native": s, "type": "soft"}
never0 = lambda s: {"native": s, "type": "soft", "never_0": "hard"}
FIX = [("P01", "indexed_vec", 0), ("P02", "prop_proj", 0), ("P03", "nat_ops", 0), ("P04", "std_axioms", 0),
       ("P05", "sorry_unused", 0), ("P06", "final_line_no_newline", 0),
       ("N01", "zero_ctor_false_proof", 1), ("N02", "false_redefined", 1), ("N03", "false_rec_bad", 1),
       ("N04", "empty_redefined", 1), ("N05", "basis_nat_rule_bad", 1), ("N06", "basis_quot_lift_type_bad", 1),
       ("N07", "prelude_bool_redefined", 1), ("N08", "yolo_decline_vs_accept", 1), ("N09", "blank_line_mid", 1),
       ("N10", "meta_line_absent", 1), ("N11", "meta_line_late", 1),
       ("U01", "sorry_use", 2), ("U02", "sorry_use_midstream", 2), ("U03", "custom_axiom_declined", 2),
       ("U04", "native_decide_axiom", 2), ("U05", "ind_unsafe", 2)]
for id, n, code in FIX:
    d = read(f"{cl}/tests/e2e/{n}.ndjson")
    add(id, {"P": "positive", "N": "negative", "U": "unsupported"}[id[0]], "con-leche tests/e2e", n + ".ndjson", d,
        soft(0) if code == 0 else never0(code), soft(code), {0: "PASS", 1: "FAIL", 2: "UNSUPPORTED"}[code])

target = write("rlt_target.ndjson", read(f"{ex}/RltTarget.ndjson"))
T = ["rlt_target"]
add("P07", "positive", "inputs", "rlt_target.ndjson", target, soft(0), soft(0), "PASS", T, "added by the addendum")
lines = target.splitlines(keepends=True)
assert b'"thm"' in lines[-1]
add("I01", "completeness", "inputs", "empty.ndjson", write("empty.ndjson", b""), soft(0), soft(0), "INCONCLUSIVE", T)
add("I02", "completeness", "inputs", "header_only.ndjson", write("header_only.ndjson", lines[0]), soft(0), soft(0), "INCONCLUSIVE", T)
add("I03", "completeness", "inputs", "cut_at_record.ndjson", write("cut_at_record.ndjson", b"".join(lines[:-1])), soft(0), soft(0),
    "INCONCLUSIVE", T)
add("I04", "completeness", "inputs", "cut_in_record.ndjson",
    write("cut_in_record.ndjson", b"".join(lines[:-1]) + lines[-1][:len(lines[-1]) // 2]), never0(1), soft(1), "FAIL", T)
add("I05", "completeness", "inputs", "misspelt_name.ndjson", write("misspelt_name.ndjson", read(f"{ex}/RltMisspelt.ndjson")), soft(0),
    soft(0), "INCONCLUSIVE", T, "leanexport panics, writes the header alone and exits 0; the bytes equal I02")
nat = read(f"{cl}/tests/e2e/nat_ops.ndjson").splitlines(keepends=True)
full = roster(b"".join(nat))
drop = [k for k, l in enumerate(nat) if l.startswith(b'{"inductive"') and roster(b"".join(nat[:k + 1]))["last"] == "Bool"]
assert len(drop) == 1 and "Bool" in full["members"]
add("I06", "completeness", "inputs", "without_bool.ndjson", write("without_bool.ndjson", b"".join(l for k, l in enumerate(nat) if k != drop[0])),
    soft(0), soft(0), "PASS", None, "nat_ops without its Bool record")
add("I10", "correspondence", "inputs", "weakened.ndjson", write("weakened.ndjson", read(f"{ex}/RltWeakened.ndjson")), soft(0), soft(0), "PASS", T,
    "rlt_target now states True: kernel PASS, correspondence UNFAITHFUL")
add("U07", "unsupported", "inputs", "hole.ndjson", write("hole.ndjson", read(f"{ex}/RltHole.ndjson")), never0(2), soft(2), "UNSUPPORTED", T,
    "added by the addendum: rlt_target : 1 + 1 = 3 := sorry")
json.dump({"registered": "2026-12-24", "limits": {"seconds": 120}, "controls": controls}, open(os.path.join(top, "controls.json"), "w"),
          indent=1, ensure_ascii=False)
print(len(controls), "controls")
