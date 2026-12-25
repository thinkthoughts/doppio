#!/usr/bin/env python3
"""dopv.py: five separate results about Doppio, from raw records (RLT-DOP-001A-HC-001, see REGISTRATION.md).

  dopv.py rebuild --src TREE --tools DIR --out EV              rebuild TREE/checker five times; TREE is a plain copy of the pinned source
  dopv.py run     --doppio F --con-leche F --root NAME=DIR... --out EV     both checkers on every registered input, from sealed copies
  dopv.py measure --doppio F --con-leche F --root NAME=DIR... --out EV     time and memory, in no category
  dopv.py seal    --evidence EV                                write EV/MANIFEST.sha256
  dopv.py assess  --evidence EV [--replay-archive F --replay-sha SHA] [--json F]

assess reads only raw facts: digests, statuses, limits, output lines. It never reads a stored verdict.
Exit of assess: 0 all five PASS; 1 at least one FAIL; 3 otherwise. Of the other commands: 0 done, 2 not done. "Done" says nothing about results.
Python 3.10+, Linux x86-64, no root."""
import argparse, collections, hashlib, json, os, re, shutil, subprocess, sys, tarfile, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); TOP = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(TOP, "..", "harness"))
import rlt_run


def parsed(data, _read=rlt_run.roster):
    """The frozen parser of rlt_run.py, with one more way of saying "this is no export": nesting beyond Python's limit."""
    try:
        return _read(data)
    except RecursionError as x:
        raise ValueError(f"nested too deeply for our parser: {x}") from None


rlt_run.roster = parsed
REG = json.load(open(TOP + "/registration.json")); PINS = REG["pins"]
P, F, I = "PASS", "FAIL", "INCONCLUSIVE"
CATEGORIES = ("BUILD", "IDENTITY", "PROOF", "CORRESPONDENCE", "AGREEMENT")
STATEMENT = "_root_.System.Platform.numBits = 64 → _root_.Doppio.Soundness.{w} _root_.Doppio.binary 0x"
sha = lambda b: hashlib.sha256(b).hexdigest()


def sha_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while b := f.read(1 << 20):
            h.update(b)
    return h.hexdigest()


def dump(path, obj):
    with open(path, "x") as f:
        json.dump(obj, f, indent=1, ensure_ascii=False)
        f.write("\n")


# ------------------------------------------------------------------------------------------------ making evidence
def git_tree(folder):
    """The Git tree id of a folder's content, computed in a repository of its own."""
    with tempfile.TemporaryDirectory() as g:
        env = {**os.environ, "GIT_DIR": g + "/g", "GIT_WORK_TREE": folder, "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null"}
        run = lambda *x: subprocess.run(["git", *x], env=env, cwd=folder, capture_output=True, text=True, check=True).stdout.strip()
        run("init", "-q"); run("-c", "core.autocrlf=false", "add", "-A", "-f", "."); return run("write-tree")


def tool_record(name, path):
    r = {"path": path, "present": bool(path and os.path.exists(path))}
    if r["present"]:
        real = os.path.realpath(path); r["sha256"] = sha_file(real)
        v = subprocess.run([path, "--version"], capture_output=True, text=True).stdout.split("\n")
        r["version"] = next((x.strip() for x in v if re.search(r"\d+\.\d+", x)), None)
        libs = subprocess.run(["ldd", real], capture_output=True, text=True).stdout
        r["libraries"] = {os.path.basename(x): sha_file(x) for x in sorted(set(re.findall(r"(/\S+)", libs))) if os.path.isfile(x)}
    return r


def rebuild(src, tools, out):
    os.makedirs(out + "/build-logs"); src = os.path.abspath(src); path = (tools and os.path.abspath(tools) + ":") + os.environ["PATH"]
    names = ("as", "ld", "objcopy", "llvm-objdump", "python3", "bash", "git")
    rec = {"source_tree": git_tree(src + "/checker"), "committed_binary": sha_file(src + "/checker/bin/doppio"), "tools": {n: tool_record(n, os.path.join(tools, n) if tools and n in ("as", "ld", "objcopy") else shutil.which(n, path=path)) for n in names},
           "system": {"uname": list(os.uname())[2:], "os": open("/etc/os-release").read().split("\n")[0], "libc": os.confstr("CS_GNU_LIBC_VERSION")}, "rows": []}
    base = {k: v for k, v in os.environ.items() if k in ("HOME", "USER", "TMPDIR")}
    rows = (("M1", "a", {"LC_ALL": "C.UTF-8"}, None), ("M2", "another/much longer/path", {"LC_ALL": "C.UTF-8"}, None), ("M3", "c", {"LC_ALL": "C", "TZ": "Asia/Tokyo"}, None),
            ("M4", "d", {"LC_ALL": "POSIX", "HOME": "/nonexistent"}, 0o077), ("M5", "e", {"LC_ALL": "C.UTF-8", "TZ": "America/Denver"}, None))
    with tempfile.TemporaryDirectory() as w:
        for id, d, env, mask in rows:
            t = f"{w}/{d}/tree"; shutil.copytree(src, t, symlinks=True); made = f"{w}/{d}/made.elf"
            absent = [n for n in names if not rec["tools"][n]["present"]]
            if absent:
                rec["rows"].append({"id": id, "started": False, "why": "tool absent: " + " ".join(absent)}); continue
            p = subprocess.run(["bash", t + "/checker/build-start.sh", t + "/checker/asm", made, "--layout", "none"], env={**base, **env, "PATH": path}, capture_output=True, text=True,
                               umask=mask if mask is not None else -1)
            open(f"{out}/build-logs/{id}.log", "x").write((p.stdout + p.stderr).replace(w, "WORK"))
            there = os.path.isfile(made)
            rec["rows"].append({"id": id, "started": True, "environment": env, "umask": mask, "exit": p.returncode, "made": there, "sha256": sha_file(made) if there else None, "bytes": os.path.getsize(made) if there else None})
    dump(out + "/build.json", rec)


def corpus():
    raw = open(TOP + "/corpus/corpus.json", "rb").read()
    return sha(raw), json.loads(raw)["rows"]


def locate(row, roots):
    if row["set"] == "arena": return os.path.join(roots["arena"], row["file"])
    if row["set"] == "mut": return os.path.join(TOP, "corpus", row["file"])
    return os.path.join(roots["e2e"], row["file"][4:]) if row["file"].startswith("e2e/") else os.path.join(TOP, "..", row["file"])


def one(engine, exe, path, seconds, as_mib=None):
    """One sealed run. Whatever goes wrong in starting it is recorded as such and is never a verdict."""
    try:
        r = rlt_run.execute(engine, exe, path, seconds, as_mib=as_mib)
    except Exception as x:
        r = {"engine": engine, "native": "not started", "error": f"{type(x).__name__}: {x}"[:300]}
    ros = r.pop("roster", None); r["records"] = ros["records"] if ros else None
    r["argv"] = [r["engine"]] + [x for x in r.get("argv", [])[1:] if x.startswith("--")]
    return r


def run(doppio, con, roots, out, only=None):
    os.makedirs(out, exist_ok=True); csha, rows = corpus()
    dump(out + "/agreement-meta.json", {"corpus_sha256": csha, "limits": REG["limits"], "host": list(os.uname())[2:], "cpu": next((x.split(":")[1].strip() for x in open("/proc/cpuinfo") if x.startswith("model name")), None)})
    with open(out + "/agreement.jsonl", "x") as f:
        for r in rows:
            if only and r["id"] not in only: continue
            p = locate(r, roots)
            f.write(json.dumps({"id": r["id"], "doppio": one("doppio", doppio, p, REG["limits"]["doppio_seconds"]), "con-leche": one("con-leche", con, p, REG["limits"]["con_leche_seconds"])}, ensure_ascii=False) + "\n"); f.flush()


def measure(doppio, con, roots, out, reps=5):
    rows = corpus()[1]; big = sorted((r for r in rows if r["set"] == "arena" and r["expect_doppio"] == 0), key=lambda r: (-r["bytes"], r["id"]))[:5] + [r for r in rows if r["id"] == "frozen:P07"]
    res = []
    for r in big:
        p = locate(r, roots)
        for e, exe, args in (("doppio", doppio, []), ("con-leche", con, ["--verified", "--jobs=1", "--"])):
            for k in range(reps):
                t = time.monotonic(); q = subprocess.Popen([exe, *args, p], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); _, st, ru = os.wait4(q.pid, 0); q.returncode = 0
                res.append({"id": r["id"], "input_bytes": r["bytes"], "engine": e, "repetition": k, "status": os.waitstatus_to_exitcode(st), "wall_s": round(time.monotonic() - t, 4),
                            "user_s": ru.ru_utime, "system_s": ru.ru_stime, "peak_rss_kib": ru.ru_maxrss})
    dump(out + "/measurements.json", {"note": "ordinary runs, one after the other; recorded without a threshold; in no category; no instruction counts", "runs": res})


def listing(ev):
    return sorted(os.path.relpath(os.path.join(d, f), ev) for d, _, fs in os.walk(ev) for f in fs if os.path.join(d, f) != os.path.join(ev, "MANIFEST.sha256"))


def seal(ev):
    with open(ev + "/MANIFEST.sha256", "w") as f:
        f.writelines(f"{sha_file(os.path.join(ev, n))}  {n}\n" for n in listing(ev))
    return sha_file(ev + "/MANIFEST.sha256")


# ------------------------------------------------------------------------------------------------ judging it
def intact(ev):
    """None, or what is wrong with the evidence folder as a whole."""
    try:
        want = dict(reversed(x.split("  ", 1)) for x in open(ev + "/MANIFEST.sha256").read().splitlines())
    except (OSError, ValueError) as x:
        return f"no readable manifest ({type(x).__name__})"
    have = listing(ev)
    if missing := sorted(set(want) - set(have)): return f"listed and absent: {missing[:3]}"
    if extra := sorted(set(have) - set(want)): return f"present and unlisted: {extra[:3]}"
    if bad := [n for n in have if sha_file(os.path.join(ev, n)) != want[n]]: return f"changed since sealing: {bad[:3]}"
    return None if have else "empty"


def verdict_of(rec, engine, pin, row):
    """(status, None) for a run that ended with a verdict on the registered bytes, else (None, reason)."""
    n = rec.get("native")
    if n in ("not started", "timeout") or not isinstance(n, int): return None, f"{engine}: {n} {rec.get('error', '')}".strip()
    if rec.get("protection") != "sealed-memfd" or rec.get("sealed_after") is not True: return None, f"{engine}: inputs were not protected"
    if rec.get("exe_sha256") != pin: return None, f"{engine}: the executable is not the registered one"
    if rec.get("input_sha256") != row["sha256"]: return None, f"{engine}: the input is not the registered one"
    if rec.get("tracer") or rec.get("seccomp"): return None, f"{engine}: a tracer or a filter is present"
    text = rec.get("stdout", "") + rec.get("stderr", "")
    if engine == "doppio":
        if n not in (0, 1, 2, 3): return None, f"doppio: status {n}, no verdict"
        if re.findall(r"^verdict (\d+)$", text, re.M) != [str(n)]: return None, f"doppio: status {n} without its verdict line"
    else:
        said = re.findall(r"^con-leche: accepted (\d+) declarations", text, re.M)
        if n not in (0, 1, 2): return None, f"con-leche: status {n}, no verdict"
        if (n == 0) != (len(said) == 1): return None, f"con-leche: status {n} and its output differ"
        if n == 0 and rec.get("records") is not None and int(said[0]) != rec["records"]: return None, f"con-leche: accepted {said[0]}, the file holds {rec['records']}"
    return n, None


def classify(row, rec):
    d, wd = verdict_of(rec.get("doppio", {}), "doppio", PINS["binary"], row)
    c, wc = verdict_of(rec.get("con-leche", {}), "con-leche", PINS["con_leche_executable"], row)
    if wd or wc: return "HARNESS_FAILURE", "; ".join(x for x in (wd, wc) if x)
    if d == 0: return ("AGREE_ACCEPT", "") if c == 0 else ("SOUNDNESS_ALARM", f"Doppio accepted what con-leche refused with {c}")
    if c == 0: return ("DISAGREE_REJECT", "Doppio rejected what con-leche accepted") if d == 1 else ("COVERAGE_GAP", f"Doppio {d}")
    if d == 1 and c == 1: return "AGREE_REJECT", ""
    return ("BOTH_DECLINE", f"Doppio {d}") if d != 1 and c == 2 else ("BOTH_REFUSE", f"Doppio {d}, con-leche {c}")


def j_agreement(ev, corpus_file=None):
    raw = open(corpus_file or TOP + "/corpus/corpus.json", "rb").read()
    if sha(raw) != PINS["corpus_json"]: return I, ["the corpus file is not the registered one"], {}
    rows = {r["id"]: r for r in json.loads(raw)["rows"]}
    try:
        recs = [json.loads(x) for x in open(ev + "/agreement.jsonl")]
    except (OSError, ValueError) as x:
        return I, [f"no readable runs ({type(x).__name__})"], {}
    if not recs: return I, ["no runs"], {}
    count = collections.Counter(r.get("id") for r in recs); why, bad, table = [], [], {}
    for name, ids in (("missing", [i for i in rows if i not in count]), ("repeated", [i for i, k in count.items() if k > 1]), ("outside the corpus", [i for i in count if i not in rows])):
        if ids: why.append(f"{len(ids)} rows {name}: {ids[:3]}")
    for r in recs:
        row = rows.get(r.get("id"))
        if row is None: continue
        cls, note = classify(row, r); table[r["id"]] = {"class": cls, "note": note, "doppio": r.get("doppio", {}).get("native"), "con-leche": r.get("con-leche", {}).get("native")}
        if cls in ("SOUNDNESS_ALARM", "DISAGREE_REJECT") and not (cls == "DISAGREE_REJECT" and row["rule"] == "unspecified"): bad.append(f"{r['id']}: {cls}: {note}")
        elif cls == "HARNESS_FAILURE": why.append(f"{r['id']}: {cls}: {note}")
        elif row["rule"] != "unspecified" and (cls in ("COVERAGE_GAP", "BOTH_DECLINE") and not row["gap_registered"] or cls == "BOTH_REFUSE" and row["rule"] != "refuse"):
            why.append(f"{r['id']}: {cls}, unregistered: {note}")
    return (F if bad else I if why else P), bad + why, table


def tested(ev, engine="doppio"):
    """The digests of the executables that ran, from the runs themselves."""
    try:
        return {json.loads(x).get(engine, {}).get("exe_sha256") for x in open(ev + "/agreement.jsonl")} - {None}
    except (OSError, ValueError):
        return set()


def j_build(ev):
    try:
        b = json.load(open(ev + "/build.json")); rows = b["rows"]; ids = [r["id"] for r in rows]
    except (OSError, ValueError, KeyError, TypeError) as x:
        return (I, [f"no readable build record ({type(x).__name__})"]), None
    if sorted(ids) != REG["rebuild_rows"]: return (I, [f"rebuild rows {ids}, registered {REG['rebuild_rows']}"]), b
    if idle := [f"{r['id']}: {r.get('why')}" for r in rows if not r.get("started")]: return (I, idle), b
    broken = [f"{r['id']}: exit {r['exit']}, file made: {r['made']}" for r in rows if r["exit"] != 0 or not r["made"]]
    return (F, broken) if broken else (P, []), b


def j_identity(build, b, ev):
    ran = tested(ev); why = []; pin = PINS["binary"]
    if b and b.get("source_tree") != PINS["checker_tree"]: why.append(f"source tree {b.get('source_tree')}, registered {PINS['checker_tree']}")
    if b and b.get("committed_binary") != pin: why.append(f"committed binary {b.get('committed_binary')}")
    if b: why += [f"{r['id']}: rebuilt {r['sha256']}" for r in b.get("rows", []) if r.get("made") and r.get("sha256") != pin and build == P]
    why += [f"tested executable {x}" for x in ran if x != pin]
    if why and (build == P or any(x != pin for x in ran)): return F, why
    if build != P: return I, ["the rebuilds are not established"]
    return (P, []) if ran else (I, ["no record of the executable that was tested"])


def read_archive(path, want):
    """{name: bytes} of a sealed archive, or a reason (str)."""
    try:
        raw = open(path, "rb").read()
    except OSError as x:
        return f"cannot read the archive ({type(x).__name__})"
    if not want or sha(raw) != want: return "the archive has another digest than the one given"
    files = {}
    try:
        with tarfile.open(path, "r:gz") as t:
            for m in t:
                n = m.name.removeprefix("./")
                if n.startswith("/") or ".." in n.split("/") or not (m.isfile() or m.isdir()) or n in files: return f"unexpected entry {n}"
                if m.isfile(): files[n] = t.extractfile(m).read()
        want = {("evidence/" + n.removeprefix("./")): h for h, n in (x.split("  ", 1) for x in files["evidence/MANIFEST.sha256"].decode().splitlines())}
    except (tarfile.TarError, KeyError, ValueError, OSError, EOFError) as x:
        return f"the archive cannot be read as evidence ({type(x).__name__})"
    if set(want) != set(files) - {"evidence/MANIFEST.sha256"}: return "the archive's files and its manifest differ"
    if any(sha(files[n]) != h for n, h in want.items()): return "a file of the archive differs from its manifest"
    return {n.removeprefix("evidence/"): b for n, b in files.items()}


def j_proof(archive, digest):
    """((result, reasons), the checked statement or None)."""
    if not archive: return (I, ["no replay evidence: gates A4 and A5 are outstanding"]), None
    a = read_archive(archive, digest)
    if isinstance(a, str): return (I, [a]), None
    text = lambda n: a.get(n, b"").decode("utf-8", "replace")
    last = {}
    for line in text("gates.tsv").splitlines():
        g, s, _, at = (line.split("\t") + [""] * 4)[:4]; last[g] = (s, at.removeprefix("attempt "))
    s, at = last.get("A4", ("NOT_RUN", ""))
    if "REHEARSAL" in "".join(x for x, _ in last.values()) or re.search(r"rehearsal=(?!no$)", text(f"attempt-{at}/environment.txt"), re.M): return (I, ["a rehearsal, which proves nothing about Doppio"]), None
    if s == "DEVIATION": return (F, ["gate A4 is DEVIATION"]), None
    if s != "PASS": return (I, [f"gate A4 is {s}"]), None
    env = text(f"attempt-{at}/environment.txt")
    if f"script {PINS['replay_script']}" not in env.splitlines(): return (I, ["made by another script than the registered replay.sh"]), None
    if last.get("UPSTREAM", ("",))[0] != "PASS": return (I, ["the replay does not record an unchanged upstream clone"]), None
    try:
        inv = json.loads(text(f"attempt-{at}/export-inventory.json"))
    except ValueError:
        return (I, ["no inventory of the export"]), None
    if inv.get("axioms") != REG["axioms"]: return (F, [f"axioms in the export: {inv.get('axioms')}"]), None
    if absent := set(REG["targets"]) - set(inv.get("targets_found", [])): return (F, [f"absent from the export: {sorted(absent)}"]), None
    logs = [text(n) for n in sorted(a) if re.fullmatch(rf"attempt-{at}/check-\d+\.log", n)]
    log = logs[-1] if logs else ""; end = (log.strip().split("\n") or [""])[-1]
    if not end.startswith("CHECKED: Doppio.sound, and the additional theorem Doppio.safe (built from nothing; axioms Classical.choice Quot.sound propext;"):
        return (I, ["gate A4 says PASS and check.sh's log does not end with CHECKED from nothing"]), None
    a5 = last.get("A5", ("NOT_RUN",))[0]
    if a5 == "DEVIATION": return (F, ["gate A5 is DEVIATION: Lean's kernel did not accept the export"]), None
    says = re.findall(r"^check: 3 statement: Doppio\.sound : (.*)$", log, re.M)
    return (P, [f"A5 (leanchecker on the export): {a5}"]), says


def j_correspondence(proof, says, ev):
    if proof != P: return I, ["the soundness proof is not established; a digest in a source text is no substitute"]
    ran = tested(ev)
    if not ran: return I, ["no record of the executable that was tested"]
    if len(says) != 1: return I, [f"{len(says)} statements in the log"]
    if not says[0].startswith(STATEMENT) or not re.fullmatch(r"[0-9a-f]{64}", says[0][len(STATEMENT):]): return F, ["the checked statement is not the registered one"]
    d = says[0][len(STATEMENT):]
    return (P, []) if ran == {d} else (F, [f"the theorem names {d}; tested: {sorted(ran)}"])


def assess(ev, archive=None, digest=None, corpus_file=None):
    res, table = {}, {}
    if wrong := intact(ev):
        res = {c: (I, [f"evidence folder: {wrong}"]) for c in CATEGORIES}
    else:
        res["BUILD"], b = j_build(ev)
        res["IDENTITY"] = j_identity(res["BUILD"][0], b, ev)
        res["PROOF"], says = j_proof(archive, digest)
        res["CORRESPONDENCE"] = j_correspondence(res["PROOF"][0], says, ev)
        *res["AGREEMENT"], table = j_agreement(ev, corpus_file)
    states = [res[c][0] for c in CATEGORIES]; rc = 1 if F in states else 0 if all(s == P for s in states) else 3
    rows = {r["id"]: r for r in corpus()[1]}; tally = {}
    for id, t in table.items():
        r = rows[id]; k = tally.setdefault(f"{r['set']}/{r['rule']}", {"inputs": 0, "as_registered": 0, "classes": {}}); k["inputs"] += 1
        k["classes"][t["class"]] = k["classes"].get(t["class"], 0) + 1
        k["as_registered"] += t["doppio"] == r["expect_doppio"] if r["expect_doppio"] is not None else (t["doppio"] in (1, 2, 3) if r["rule"] == "refuse" else t["class"] not in ("SOUNDNESS_ALARM", "HARNESS_FAILURE"))
    return {"registration": REG["id"], "categories": {c: {"result": res[c][0], "reasons": res[c][1]} for c in CATEGORIES}, "exit": rc, "rlt_rv_admitted": False, "independent_acceptance": False,
            "arena": tally, "rows": table, "evidence_manifest": sha_file(ev + "/MANIFEST.sha256") if os.path.exists(ev + "/MANIFEST.sha256") else None, "replay_archive": digest}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("command", choices=("rebuild", "run", "measure", "seal", "assess"))
    for x in ("src", "tools", "out", "doppio", "con-leche", "evidence", "replay-archive", "replay-sha", "json"): ap.add_argument("--" + x)
    ap.add_argument("--root", action="append", default=[]); a = ap.parse_args(); roots = dict(x.split("=", 1) for x in a.root)
    if a.command == "rebuild": rebuild(a.src, a.tools, a.out)
    elif a.command == "run": run(os.path.abspath(a.doppio), os.path.abspath(a.con_leche), roots, a.out)
    elif a.command == "measure": measure(os.path.abspath(a.doppio), os.path.abspath(a.con_leche), roots, a.out)
    elif a.command == "seal": print("manifest", seal(a.evidence))
    else:
        r = assess(a.evidence, a.replay_archive, a.replay_sha)
        if a.json: dump(a.json, r)
        for c in CATEGORIES:
            x = r["categories"][c]; print(f"{c:15} {x['result']:13} {'; '.join(x['reasons'])[:300]}")
        for k, t in sorted(r["arena"].items()): print(f"  {k:18} {t['as_registered']} of {t['inputs']} as registered  {t['classes']}")
        print(f"exit {r['exit']}"); sys.exit(r["exit"])


if __name__ == "__main__":
    main()
