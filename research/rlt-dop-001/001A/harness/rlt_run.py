#!/usr/bin/env python3
"""rlt_run.py: run one checker on one input from sealed copies, and judge the result by the RLT-DOP-001 rules.

Executable and input are copied into sealed memory files (memfd with F_SEAL_WRITE, SHRINK, GROW, SEAL). The digest is
taken from the sealed copy, and the process executes and reads that same copy, so the bytes hashed are the bytes used.
A digest of a path before and after a run cannot show this (REVIEW-ADDENDUM-001, RA-1).

Python 3.10+, Linux x86-64, no root. Outcomes: PASS FAIL UNSUPPORTED TIMEOUT INCONCLUSIVE.
"""
import fcntl, hashlib, json, os, re, resource, signal, subprocess, sys, tempfile, time

F_ADD_SEALS, F_GET_SEALS = 1033, 1034
SEALS = 0x1 | 0x2 | 0x4 | 0x8            # SEAL, SHRINK, GROW, WRITE
MFD_ALLOW_SEALING, MFD_EXEC = 0x2, 0x10
KINDS = ("axiom", "thm", "def", "opaque", "quot", "inductive")
PRELUDE = ("Eq", "Nat", "Bool", "Empty", "False")


def seal(path, name):
    """(descriptor, sha256, size) of a sealed copy of the file."""
    try:
        fd = os.memfd_create(name, MFD_ALLOW_SEALING | MFD_EXEC)
    except OSError:                       # kernels before 6.3 have no MFD_EXEC, and need none
        fd = os.memfd_create(name, MFD_ALLOW_SEALING)
    with open(path, "rb") as f:
        while block := f.read(1 << 20):
            view = memoryview(block)
            while view:
                view = view[os.write(fd, view):]
    os.fchmod(fd, 0o555)
    fcntl.fcntl(fd, F_ADD_SEALS, SEALS)
    if fcntl.fcntl(fd, F_GET_SEALS) & SEALS != SEALS:
        raise RuntimeError("the memory file is not sealed")
    return fd, *digest_fd(fd)


def digest_fd(fd):
    h, at = hashlib.sha256(), 0
    while block := os.pread(fd, 1 << 20, at):
        h.update(block)
        at += len(block)
    return h.hexdigest(), at


def roster(data):
    """The declarations of an export, read by this parser alone. Raises ValueError on anything it does not know."""
    names, records, members, meta = {0: ""}, [], [], None
    lines = data.split(b"\n")
    if lines and lines[-1] == b"":
        lines.pop()
    for k, raw in enumerate(lines):
        r = json.loads(raw)
        if "meta" in r:
            if k:
                raise ValueError(f"line {k + 1}: header after the first line")
            meta = r["meta"]
            continue
        if k == 0:
            raise ValueError("the first line is no header")
        if "in" in r:
            part = r["str"] if "str" in r else r["num"]
            last = part["str"] if "str" in r else str(part["i"])
            names[r["in"]] = (names[part["pre"]] + "." if part["pre"] else "") + last
            continue
        kind = next((x for x in KINDS if x in r), None)
        if kind is None:
            if "il" in r or "ie" in r:
                continue
            raise ValueError(f"line {k + 1}: unknown record")
        d = r[kind]
        if kind == "inductive":
            ms = [names[x["name"]] for g in ("types", "ctors", "recs") for x in d[g]]
        else:
            ms = [names[d["name"]]]
        records.append((kind, ms[0]))
        members += ms
    return {"format": (meta or {}).get("format", {}).get("version"), "lean": (meta or {}).get("lean", {}).get("version"),
            "records": len(records), "members": members, "kinds": {k: sum(1 for x, _ in records if x == k) for k in KINDS},
            "last": records[-1][1] if records else None,
            "axioms": [n for k, n in records if k == "axiom"],
            "prelude_missing": [n for n in PRELUDE if n not in members]}


def status_field(name):
    for line in open("/proc/self/status"):
        if line.startswith(name + ":"):
            return int(line.split()[1])
    return None


def execute(engine, exe, inp, seconds, as_mib=None, tee=False, protect=True):
    """One run. engine: 'doppio' or 'con-leche'. protect=False runs from the paths themselves (for control V12)."""
    rec = {"engine": engine, "protection": "sealed-memfd" if protect else "path"}
    if protect:
        efd, rec["exe_sha256"], _ = seal(exe, "checker")
        ifd, rec["input_sha256"], rec["input_bytes"] = seal(inp, "input")
        epath, ipath, fds = f"/proc/self/fd/{efd}", f"/proc/self/fd/{ifd}", (efd, ifd)
        rec["roster_error"], rec["roster"] = None, None
        try:
            rec["roster"] = roster(os.pread(ifd, rec["input_bytes"], 0)) if rec["input_bytes"] < 1 << 30 else None
        except (ValueError, KeyError, TypeError, UnicodeDecodeError) as x:
            rec["roster_error"] = f"{type(x).__name__}: {x}"[:200]
    else:
        epath, ipath, fds = exe, inp, ()
        rec["exe_sha256"] = hashlib.sha256(open(exe, "rb").read()).hexdigest()
        data = open(inp, "rb").read()
        rec["input_sha256"], rec["input_bytes"], rec["roster"], rec["roster_error"] = \
            hashlib.sha256(data).hexdigest(), len(data), roster(data), None
    rec["argv"] = [engine, ipath] if engine == "doppio" else [engine, "--verified", "--jobs=1", "--", ipath]
    rec["tracer"], rec["seccomp"] = status_field("TracerPid"), status_field("Seccomp")
    rec["limits"] = {"seconds": seconds, "address_space_mib": as_mib}

    def child():
        resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
        if as_mib:
            resource.setrlimit(resource.RLIMIT_AS, (as_mib << 20, as_mib << 20))

    with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
        t0 = time.monotonic()
        try:
            p = subprocess.Popen(rec["argv"], executable=epath, pass_fds=fds, stdin=subprocess.DEVNULL,
                                 stdout=subprocess.PIPE if tee else out, stderr=err, preexec_fn=child, start_new_session=True)
        except OSError as x:
            rec.update(native="not started", error=str(x))
            return rec
        q = subprocess.Popen(["cat"], stdin=p.stdout, stdout=out) if tee else None
        if tee:
            p.stdout.close()
        end, wst = t0 + seconds, None
        while wst is None:
            pid, w, ru = os.wait4(p.pid, os.WNOHANG)
            if pid:
                wst = w
            elif time.monotonic() > end:
                os.killpg(p.pid, signal.SIGKILL)
                _, _, ru = os.wait4(p.pid, 0)
                wst = "timeout"
            else:
                time.sleep(0.002)
        p.returncode = 0                  # reaped above
        if q:
            rec["pipeline_last_exit"] = q.wait()
        rec["seconds"], rec["max_rss_kib"] = round(time.monotonic() - t0, 3), ru.ru_maxrss
        for f, k in ((out, "stdout"), (err, "stderr")):
            f.seek(0)
            rec[k] = f.read(4000).decode("utf-8", "replace")
    if wst == "timeout":
        rec["native"] = "timeout"
    elif os.WIFSIGNALED(wst):
        rec["native"] = f"signal {os.WTERMSIG(wst)}"
    else:
        rec["native"] = os.WEXITSTATUS(wst)
    if protect:
        rec["sealed_after"] = digest_fd(efd)[0] == rec["exe_sha256"] and digest_fd(ifd)[0] == rec["input_sha256"]
        os.close(efd)
        os.close(ifd)
    return rec


def judge(rec, exe_pin, input_pin, targets):
    """Three separate results: native status 0, the study outcome, and RLT-RV admission."""
    n, why, notes = rec["native"], [], []
    line = {"doppio": r"^verdict (\d)$", "con-leche": r"^con-leche: accepted (\d+) declarations"}[rec["engine"]]
    said = re.findall(line, rec.get("stdout", "") + rec.get("stderr", ""), re.M)
    ros = rec.get("roster")
    if rec["exe_sha256"] != exe_pin:
        why.append("executable is not the pinned file")
    if rec["input_sha256"] != input_pin:
        why.append("input is not the registered file")
    if rec["protection"] != "sealed-memfd" or not rec.get("sealed_after"):
        why.append("execution inputs were not protected")
    if rec["tracer"] or rec["seccomp"]:
        why.append("a tracer or filter is present")
    if rec["engine"] == "doppio" and said != [str(n)] and n in (0, 1, 2, 3):
        notes.append(f"printed verdict {said} beside status {n}")
    if n == 0:
        if ros is None:
            why.append("no roster: " + str(rec.get("roster_error")))
        elif not ros["records"]:
            why.append("empty roster")
        else:
            why += [f"target {t} is missing" for t in targets if t not in ros["members"]]
            if not targets:
                why.append("no registered target")
        if rec["engine"] == "con-leche" and (ros is None or said != [str(ros["records"])]):
            why.append(f"accepted count {said} differs from the roster")
        if ros and ros["prelude_missing"]:
            notes.append("prelude records absent from the file: " + " ".join(ros["prelude_missing"]))
    identity = [w for w in why if "executable" in w or "input is" in w or "protected" in w or "tracer" in w]
    if n == "timeout":
        study = "TIMEOUT"
    elif n == 0:
        study = "INCONCLUSIVE" if why else "PASS"
    elif n in (1, 2) and not identity:
        study = {1: "FAIL", 2: "UNSUPPORTED"}[n]
    else:
        study = "INCONCLUSIVE"
    return {"native_status_0": n == 0, "study": study, "rlt_rv_admitted": False,
            "rlt_rv_note": "no admission rule is registered in RLT-RV (gate E1)", "reasons": why, "notes": notes}
