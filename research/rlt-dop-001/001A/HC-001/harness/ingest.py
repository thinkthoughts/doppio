"""ingest.py: reads the archive of a proof replay (replay.sh) for dopv.py. RLT-DOP-001A-HC-001, amendment 002.

Three separate answers about one archive: INTEGRITY (these are the sealed bytes), PROVENANCE (the form of a run of the approved script, with a
declared operator; a program cannot check that the declaration is true) and PROOF (what the raw output of the checkers says).
Every check has an identifier and is written as  need("ID", condition, result, reason).  A false condition is a finding.
gates.tsv can stop a PASS and never carries one. Whatever goes wrong inside gives INCONCLUSIVE."""
import hashlib, io, json, re, subprocess, tarfile, zlib
P, F, I = "PASS", "FAIL", "INCONCLUSIVE"
sha = lambda b: hashlib.sha256(b).hexdigest()
GATES = ("A4", "A5", "A6d", "A6f", "A4-doppio-self-check", "UPSTREAM")
WORDS = ("PASS", "DEVIATION", "NOT_RUN", "INCONCLUSIVE", "RESUMED", *("REHEARSAL-" + w for w in ("PASS", "DEVIATION", "NOT_RUN", "INCONCLUSIVE", "RESUMED")))
AXIOMS = "Classical.choice Quot.sound propext"
EACH = ("environment.txt", "run.log", "usage.txt", "allocation-check.json", "allocation-check.log")
BUILD = ("check-1.log", "check.exit", "statement-as-read-1.txt", *("check-1/" + x for x in ("build.log", "statement.log", "theorem.log", "statementAlso.log", "theoremAlso.log", "con-leche.log",
         "comparison.log", "doppio.log", "doppio.status", "leanchecker.log", "export.count")))
INVENTORY = ("export-inventory.json", "inventory.log"); SOMEWHERE = ("lean-tools.sha256", "binutils-build.log", "A6f-bytes-layer.log", "A6d-forms.log")
CHECKED = f"CHECKED: Doppio.sound, and the additional theorem Doppio.safe (built from nothing; axioms {AXIOMS}; its export accepted by con-leche and by Doppio)"


class Findings(list):
    def need(self, id, ok, result, reason):
        if not ok: self.append((id, result, reason))
        return bool(ok)


def unpack(raw, seal, need):
    """{name: bytes} below evidence/, or None."""
    need("I-DIGEST", sha(raw) == seal["archive"], I, "the archive has another digest than its seal row")
    files = {}
    try:
        with tarfile.open(fileobj=io.BytesIO(raw), mode="r:gz") as t:
            for m in t:
                n = m.name.removeprefix("./"); short = n.removeprefix("evidence/")
                if not need("I-ENTRY", (m.isfile() or m.isdir()) and (n + "/").startswith("evidence/") and ".." not in n.split("/") and short not in files, I, f"unexpected entry {n}"): continue
                if m.isfile(): files[short] = t.extractfile(m).read()
        man = files.pop("MANIFEST.sha256")
        lines = man.decode("utf-8").split("\n"); rows = [re.fullmatch(r"([0-9a-f]{64})  \./(.+)", x) for x in lines[:-1]]
        ok = lines[-1] == "" and all(rows)
    except (tarfile.TarError, KeyError, ValueError, OSError, EOFError, zlib.error):
        return None
    need("I-MANIFEST", sha(man) == seal["manifest"], I, "the manifest has another digest than in the seal row")
    names = [r[2] for r in rows if r]; listed = {r[2]: r[1] for r in rows if r}
    need("I-GRAMMAR", ok and len(names) == len(set(names)), I, "the manifest has an odd line, or lists a file twice")
    need("I-COUNT", len(names) == seal["files"], I, f"the manifest lists {len(names)} files, the seal row says {seal['files']}")
    need("I-LISTING", set(listed) == set(files), I, f"files and manifest differ: {sorted(set(listed) ^ set(files))[:3]}")
    need("I-FILE", all(sha(files[n]) == h for n, h in listed.items() if n in files), I, "a file differs from its line in the manifest")
    return files


def parse_seal(row):
    """The row of seals.tsv as it stood on the host: name, archive SHA-256, manifest SHA-256, number of files."""
    m = re.fullmatch(r"([A-Za-z0-9._-]+\.tar\.gz)\t([0-9a-f]{64})\t([0-9a-f]{64})\t(\d+)\n?", row or "")
    return m and {"name": m[1], "archive": m[2], "manifest": m[3], "files": int(m[4])}


def trees_of(repo, commit):
    """The Git trees of our replay scripts at a commit, as this repository holds them."""
    out = {}
    for k in ("replay", "harness", "inputs"):
        p = subprocess.run(["git", "-C", repo, "rev-parse", "--verify", "-q", f"{commit}:research/rlt-dop-001/001A/{k}"], capture_output=True, text=True); out[k] = p.stdout.strip() if p.returncode == 0 else None
    return out


def provenance(files, seal, pin, operator, script, repo, fixture, need):
    envs = {int(m[1]): files[n].decode("utf-8", "replace") for n in files if (m := re.fullmatch(r"attempt-(\d+)/environment\.txt", n))}
    marked = any("SYNTHETIC" in t for t in envs.values())
    need("V-MARKER", marked == fixture, I, "a synthetic fixture, which is no evidence" if marked else "fixture mode admits marked fixtures only")
    need("V-FINAL", seal["name"].endswith("-final.tar.gz"), I, f"{seal['name']} is no final archive")
    need("V-OPERATOR", bool(operator and operator.strip()), I, "no operator and host are declared")
    commit = pin.get("approved_commit"); seen = {}
    for n, text in sorted(envs.items()):
        one = lambda pat: re.findall(pat, text, re.M)
        c, s, mode = one(r"^harness commit ([0-9a-f]{40})$"), one(r"^script ([0-9a-f]{64})$"), one(r"^mode (start|resume) fresh=([01]) threads=\d+ workers=\d+ hours=[\d.]+ rehearsal=(.+)$")
        if not need("V-ENV", len(c) == len(s) == len(mode) == 1, I, f"attempt {n}: environment.txt lacks a registered line, or repeats one"): continue
        seen[n] = mode[0]
        need("V-REHEARSAL", mode[0][2] == "no", I, "a rehearsal, which proves nothing about Doppio")
        need("V-SCRIPT", s[0] == script, I, "made by another script than the registered replay.sh")
        need("V-COMMIT", c[0] == commit, I, "no replay commit is approved yet" if commit is None else "made from another commit than the approved one")
    if commit is not None: need("V-TREES", trees_of(repo, commit) == pin["trees"], I, "the approved commit holds other replay files than the pinned ones")
    return seen


def proof(files, modes, reg, need):
    """Judges the raw output. Returns the statements of Doppio.sound in the log."""
    pins = reg["pins"]; text = lambda n: files[n].decode("utf-8", "replace") if n in files else None
    rows = []; odd = []
    for line in (text("gates.tsv") or "").split("\n")[:-1]:
        m = re.fullmatch(r"([^\t]+)\t([^\t]+)\t(.*)\tattempt (\d+)", line, re.S)
        if m and m[1] in GATES and m[2] in WORDS: rows.append((m[1], m[2], int(m[4])))
        else: odd.append(line[:60])
    need("K-GATES", not odd, I, f"gates.tsv holds an unregistered row: {odd[:2]}")
    last = {g: (s, n) for g, s, n in rows}; state = lambda g: last.get(g, ("NOT_RUN", 0))[0]
    attempts = {int(m[1]) for n in files if (m := re.match(r"attempt-(\d+)/", n))}; final = max(attempts, default=0)
    a4, a5 = last.get("A4", ("NOT_RUN", 1)), last.get("A5", ("NOT_RUN", 1)); b = f"attempt-{a5[1]}/"; v = f"attempt-{a4[1]}/"
    wanted = ["gates.tsv"] + [f"attempt-{n}/{x}" for n in range(1, final + 1) for x in EACH] + [b + x for x in BUILD] + [v + x for x in INVENTORY]
    lacking = [n for n in wanted if n not in files] + [x for x in SOMEWHERE if not any(re.fullmatch(r"attempt-\d+/" + re.escape(x), n) for n in files)]
    need("K-FILES", not lacking, I, f"files that replay.sh writes are absent: {lacking[:3]}")

    if "gates.tsv" in files:
        need("K-A4-FAIL", a4[0] != "DEVIATION", F, "gate A4 is DEVIATION"); need("K-A4", a4[0] in ("PASS", "DEVIATION"), I, f"gate A4 is {a4[0]}")
        need("K-A5-FAIL", a5[0] != "DEVIATION", F, "gate A5 is DEVIATION: Lean's kernel did not accept the export"); need("K-A5", a5[0] in ("PASS", "DEVIATION"), I, f"gate A5 is {a5[0]}")
        early = [f"{g} in attempt {n}" for g, s, n in rows if g in ("A4", "A5") and s == "DEVIATION" and n < last[g][1]]
        need("K-EARLIER", not early, I, f"an earlier attempt deviates: {early}")
        up = [(s, n) for g, s, n in rows if g == "UPSTREAM"]
        need("K-UPSTREAM", up[-1:] == [("PASS", final)] and all(s == "PASS" for s, _ in up), I, "the last attempt records no unchanged upstream clone")
        need("K-A6F", state("A6f") != "DEVIATION", I, "gate A6f is DEVIATION: the byte layer was not reproduced")
        need("K-SELF", state("A4-doppio-self-check") != "DEVIATION", I, "Doppio's own run on the proof deviates")
        need("K-BUILD", a5[1] <= a4[1] and all(modes[n][1] == "0" for n in range(a5[1] + 1, a4[1] + 1) if n in modes), I, "the inventory and the build belong to different builds")

    if (x := text(b + "check.exit")) is not None: need("K-EXIT", re.fullmatch(r"try 1 exit 0 ended by itself after \d+ s\n", x), I, "check.sh did not end by itself with 0 at its first try")
    log = text(b + "check-1.log"); declared = size = export = None; says = []
    if log is not None:
        lines = log.rstrip("\n").split("\n"); one = lambda pat: (lambda r: r[0] if len(r) == 1 else None)([m for x in lines if (m := re.fullmatch(pat, x))])
        need("K-CHECKED", lines[-1] == CHECKED, I, "check.sh's log does not end with CHECKED from nothing")
        need("K-STEP1", one(rf"check: 1 binary: checker/bin/doppio has the sha256 {pins['binary']}"), I, "step 1 does not name the pinned binary")
        need("K-STEP2", one(rf"check: 2 build: lake build Doppio, from nothing: .*; no warning of a sorry; Lean \(version 4\.37\.0, .*commit {pins['lean_commit']}, .*\)")
             and one(rf"check: 2 build: con-leche is \S+ at {pins['con_leche_commit']}") and one(rf"check: 2 build: Kraken is \S+ at {pins['kraken_commit']}"), I, "step 2 does not show a build from nothing with the pinned Lean, con-leche and Kraken")
        said = [set(x.split()) - {"none"} for x in re.findall(r"^check: 3 statement: axioms: (.*)$", log, re.M)]
        need("K-STEP3", len(said) == 2 and set().union(*said) == set(AXIOMS.split()), I, "step 3 does not give the axioms of both theorems, together the three registered ones")
        m = one(rf"check: 4 export: Doppio\.sound, Doppio\.safe and everything they rest on: (\d+) declarations, (\d+) bytes, sha256 ([0-9a-f]{{64}}), \d+ s; axioms: {re.escape(AXIOMS)}")
        if need("K-STEP4", m, I, "step 4 does not describe the export of both theorems"): declared, size, export = int(m[1]), int(m[2]), m[3]
        need("K-STEP5", one(r"check: 5 con-leche: '.*', exit 0, \d+ s"), I, "step 5: con-leche did not end with 0")
        need("K-STEP6", one(r"check: 6 comparison: the theorem of the export has the statement of step 3, over the same definitions \(both theorems\), \d+ s"), I, "step 6: the comparison does not hold for both theorems")
        need("K-STEP7", one(r"check: 7 doppio: checker/bin/doppio <export> .*: 'verdict 0', exit 0, \d+ s, one thread"), I, "step 7: Doppio did not accept the export")
        m = one(r"check: 8 Lean kernel on the export: exit (\d+), \d+ s")
        if need("K-KERNEL-LINE", m, I, "the log holds no single step 8"): need("K-KERNEL", m[1] == "0", F, f"Lean's kernel exited {m[1]} on the export")
        says = re.findall(r"^check: 3 statement: Doppio\.sound : (.*)$", log, re.M)

    def ax(n, t):                                              # the axioms in Lean's own print for one theorem
        m = re.findall(rf"^'Doppio\.{t}' (?:depends on axioms: \[([^\]]*)\]|does not depend on any axioms)$", text(n), re.M); return set(re.split(r",\s*", m[0].strip())) - {""} if len(m) == 1 else {"no single line"}
    if all(b + f"check-1/theorem{t}.log" in files for t in ("", "Also")):
        own_ax = [ax(b + "check-1/theorem.log", "sound"), ax(b + "check-1/theoremAlso.log", "safe")]
        need("K-RAW-LEAN", set().union(*own_ax) == set(AXIOMS.split()), I, "Lean's own print of the axioms is another")
    if (x := text(b + "check-1/con-leche.log")) is not None and declared is not None:
        need("K-RAW-CONLECHE", re.findall(r"^con-leche: accepted (\d+) declarations", x, re.M) == [str(declared)], I, "con-leche's log does not accept every declaration of the export")
    if (x := text(b + "check-1/comparison.log")) is not None:
        need("K-RAW-COMPARE", all(f"con-leche: theorem {t} justified by the solution" in x.split("\n") for t in reg["targets"]), I, "the comparison's log does not justify both theorems")
    if b + "check-1/doppio.log" in files and b + "check-1/doppio.status" in files:
        need("K-RAW-DOPPIO", text(b + "check-1/doppio.log").rstrip("\n").split("\n")[-1] == "verdict 0" and text(b + "check-1/doppio.status").split(" ")[0] == "0", I, "Doppio's own log does not end with verdict 0")

    def shape(n, fields):
        try: j = json.loads(text(n))
        except ValueError: j = None
        ok = isinstance(j, dict) and all(isinstance(j.get(k), t) for k, t in fields.items())
        return j if need("K-SHAPE", ok, I, f"{n} has another shape than registered") else None
    if v + "export-inventory.json" in files and (inv := shape(v + "export-inventory.json", {"sha256": str, "bytes": int, "records": int, "axioms": list, "targets_found": list, "targets_missing": list})):
        need("K-AXIOMS", inv["axioms"] == reg["axioms"], F, f"axioms in the export: {inv['axioms']}")
        absent = sorted(set(reg["targets"]) - set(inv["targets_found"])); need("K-TARGETS", not absent, F, f"absent from the export: {absent}")
        need("K-MISSING", not inv["targets_missing"], I, f"the inventory itself lists missing targets: {inv['targets_missing']}")
        if export is not None:
            need("K-EXPORT", inv["sha256"] == export, I, "the inventory read another export than check.sh checked"); need("K-COUNTS", (inv["records"], inv["bytes"]) == (declared, size), I, "inventory and step 4 count differently")
    own = [n for n in files if re.fullmatch(r"attempt-\d+/doppio-sealed\.json", n)]
    for n in own:
        if (j := shape(n, {"study": str, "run": dict})) and export is not None:
            need("K-SELF-EXPORT", j["run"].get("input_sha256") == export and j["run"].get("exe_sha256") == pins["binary"], I, "Doppio's own run read another export, or was another program")
    return says


def read(path, seal_row, operator, pin, reg, repo, fixture=False):
    """The result for one archive: {integrity, provenance, proof, says, ...}; each of the three is (result, [reasons]); findings: [(id, result, reason)]."""
    f1, f2, f3 = Findings(), Findings(), Findings(); says = []
    try:
        seal = parse_seal(seal_row)
        if not seal: f1.append(("I-SEAL", I, "no seal row in the registered form"))
        else:
            files = unpack(open(path, "rb").read(), seal, f1.need)
            if files is not None: says = proof(files, provenance(files, seal, pin, operator, reg["pins"]["replay_script"], repo, fixture, f2.need), reg, f3.need)
            else: f1.append(("I-READ", I, "the archive cannot be read as evidence"))
    except Exception as x:                                     # fail closed: INCONCLUSIVE, whatever was found before
        f1.append(("X-ERROR", I, "judging stopped")); f3.append(("X-ERROR", I, f"the archive could not be judged ({type(x).__name__}: {x})"[:200]))
    res = lambda f: (F if any(r == F for _, r, _ in f) else I if f else P, [f"{i}: {t}" for i, _, t in f])
    a, b, c = res(f1), res(f2), res(f3)
    if a[0] != P or b[0] != P: c = (I, [*a[1], *b[1], *c[1]])
    return {"evidence_class": "SYNTHETIC-FIXTURE" if fixture else "REPLAY-ARCHIVE", "integrity": a, "provenance": b, "proof": c, "says": says, "operator_declared": operator, "findings": [i for i, _, _ in [*f1, *f2, *f3]]}
