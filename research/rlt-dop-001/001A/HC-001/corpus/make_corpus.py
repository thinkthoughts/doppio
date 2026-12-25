#!/usr/bin/env python3
"""make_corpus.py <arena folder with good/ bad/> <con-leche tests/e2e> <new folder> : builds the registered corpus HC-001.

Deterministic: the same three sources give the same bytes. Writes <new folder>/mut/*.ndjson and <new folder>/corpus.json.
corpus.json lists every input by digest; the harness runs only files whose digest is listed there."""
import hashlib, json, os, re, sys
arena, e2e, out = sys.argv[1:4]
here = os.path.dirname(os.path.abspath(__file__)); A = os.path.dirname(os.path.dirname(here))
sha = lambda b: hashlib.sha256(b).hexdigest()
rd = lambda p: open(p, "rb").read()
DECLINES = {"bad/tutorial/047_inductBadNonSort2", "bad/tutorial/140_falseFromUnsafe", "bad/tutorial/141_falseFromPartial",
            "good/other/level-index-out-of-order", "good/other/sparse-name-index", "good/tutorial/034_letTypeDep",
            "good/tutorial/035_letRed", "good/tutorial/107_proofIrrelevanceUnderBinder"}
os.makedirs(out + "/mut")
rows = []

def add(id, set_, where, data, expect, rule, gap=False, note=""):
    rows.append({"id": id, "set": set_, "file": where, "sha256": sha(data), "bytes": len(data), "expect_doppio": expect, "rule": rule,
                 "gap_registered": gap, "note": note})

for d, _, fs in sorted(os.walk(arena)):
    for f in sorted(fs):
        if f.endswith(".ndjson"):
            n = os.path.relpath(os.path.join(d, f), arena); k = n[:-7]
            dec = k in DECLINES
            add("arena:" + k, "arena", n, rd(os.path.join(d, f)), 2 if dec else 0 if n.startswith("good/") else 1,
                "accept" if n.startswith("good/") else "refuse", dec)
for c in json.load(open(A + "/001A/controls.json" if os.path.exists(A + "/001A/controls.json") else os.path.dirname(here) + "/../controls.json"))["controls"]:
    p = e2e if c["source"].startswith("con-leche") else os.path.dirname(here) + "/../inputs"
    b = rd(f"{p}/{c['file']}")
    assert sha(b) == c["sha256"], c["id"]
    x = c["expect"]["doppio"]["native"]
    add("frozen:" + c["id"], "frozen", ("e2e/" if c["source"].startswith("con-leche") else "inputs/") + c["file"], b, x,
        "accept" if x == 0 else "refuse", x == 2, c["note"])

# ---- deliberately defective copies of one small accepted export (control P07)
base = rd(os.path.dirname(here) + "/../inputs/rlt_target.ndjson"); L = base.decode().split("\n")
assert L[-1] == ""; L = L[:-1]
thm = next(i for i, x in enumerate(L) if '"thm"' in x and i > len(L) - 3); T = json.loads(L[thm])["thm"]
expr = max(i for i, x in enumerate(L) if '"ie"' in x)
dump = lambda o: json.dumps(o, separators=(",", ":"), ensure_ascii=False)
def with_thm(**kw):
    t = {**T, **kw}; t = {k: v for k, v in t.items() if v is not None}
    return L[:thm] + [dump({"thm": t})] + L[thm + 1:]
J = lambda ls: ("\n".join(ls) + "\n").encode()
def X(id, data, note): add("mut:" + id, "mut", f"mut/{id}.ndjson", data, None, "refuse", note=note); open(f"{out}/mut/{id}.ndjson", "xb").write(data)
def U(id, data, note): add("mut:" + id, "mut", f"mut/{id}.ndjson", data, None, "unspecified", note=note); open(f"{out}/mut/{id}.ndjson", "xb").write(data)
X("X01", base[:-len(L[-1]) // 2 - 1], "cut inside the last record")
X("X02", J(L[:thm] + ["{}"] + L[thm:]), "an empty object as a record")
X("X03", J(L[:thm] + ["this is no JSON"] + L[thm:]), "a line that is no JSON")
X("X04", J(L).replace(b'"str":"rlt_target"', b'"str":"rlt_\xff\xfetarget"'), "bytes that are no UTF-8 inside a name")
X("X05", J(L[1:]), "header removed")
X("X06", J(L + [L[0]]), "header repeated at the end")
X("X07", J([L[1], L[0]] + L[2:]), "header in second place")
X("X08", J(L[:thm] + ['{"claim":{"name":1}}'] + L[thm:]), "a record of an unknown kind")
X("X09", J(with_thm(value=10 ** 6)), "value points at an expression that was never given")
X("X10", J(with_thm(name=10 ** 6)), "name points at a name that was never given")
X("X11", J(L + [L[thm]]), "the theorem declared twice")
X("X13", J(with_thm(value=-1)), "a negative index")
X("X14", J(with_thm(value=str(T["value"]))), "an index written as text")
X("X15", J(L[:thm] + [dump({"thm": T}).replace(f'"value":{T["value"]}', f'"value":{T["value"]}.5')] + L[thm + 1:]), "an index with a fraction")
X("X16", J(with_thm(value=2 ** 64 + T["value"])), "an index above 2^64 that equals the right one modulo 2^64")
X("X17", J(L[:thm]) + b"\0" + J(L[thm:]), "a NUL byte between two records")
X("X18", J(with_thm(value=T["type"])), "the statement given as its own proof")
X("X19", J(with_thm(value=T["type"], type=T["value"])), "statement and proof exchanged")
X("X21", J(L[:thm] + ["[" + L[thm] + "]"] + L[thm + 1:]), "a record wrapped in a list")
X("X22", J(L[:thm] + ["[" * 100000] + L[thm:]), "100,000 opening brackets")
X("X23", J(with_thm(value=None)), "theorem without a proof field")
U("T01", base[:-1], "no newline at the end")
U("T02", base.replace(b"\n", b"\r\n"), "Windows line ends")
U("T03", J([x + "  " for x in L]), "spaces at line ends")
U("T04", base + b"\n", "an empty line at the end")
U("T05", J(L[:thm] + [dump({"thm": {**T, "extra": 1}})] + L[thm + 1:]), "an unknown extra field")
U("T06", J(L[:thm] + [dump({"thm": dict(reversed(list(T.items())))})] + L[thm + 1:]), "fields in another order")
U("T07", b"\xef\xbb\xbf" + base, "a byte order mark")
U("T08", J(L[:expr + 1] + [L[expr]] + L[expr + 1:]), "one expression line given twice")
U("T09", J(L[:thm] + [dump({"thm": T})[:-2] + f',"value":{T["type"]}' + "}}"] + L[thm + 1:]), "the proof field twice, the second one wrong")
assert len({r["id"] for r in rows}) == len(rows)
doc = {"corpus": "HC-001", "rows": rows}
open(out + "/corpus.json", "x").write(json.dumps(doc, indent=1, ensure_ascii=False) + "\n")
c = {}
for r in rows: c[r["set"], r["rule"]] = c.get((r["set"], r["rule"]), 0) + 1
print(len(rows), "inputs", c); print("corpus.json", sha(rd(out + "/corpus.json")))
