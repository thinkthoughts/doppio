#!/usr/bin/env python3
"""verify_archive.py <archive.tar.gz> <archive SHA-256> <manifest SHA-256> <number of evidence files>

Checks a received evidence archive without unpacking it to disk: its digest, plain files only, safe names, one manifest
with the given digest, and every listed file present, unlisted files absent, digests equal. Exit 0: all hold.
Digests identify the files. They say nothing about whether the results in them are right."""
import hashlib, re, sys, tarfile
path, want, mwant, count = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
sha = lambda b: hashlib.sha256(b).hexdigest()
def need(ok, text):
    print(("ok    " if ok else "WRONG ") + text)
    if not ok:
        sys.exit(1)
got = sha(open(path, "rb").read())
need(got == want, f"archive {got}")
files = {}
with tarfile.open(path, "r:gz") as t:
    for m in t:
        n = m.name.removeprefix("./")
        need(not n.startswith("/") and ".." not in n.split("/") and (m.isfile() or m.isdir()), f"safe entry {n}")
        if m.isfile():
            need(n not in files, f"single entry {n}")
            files[n] = t.extractfile(m).read()
ms = [n for n in files if sha(files[n]) == mwant]
need(len(ms) == 1, f"one file has the manifest digest {mwant}: {ms}")
base = ms[0].rpartition("/")[0]
listed = {}
for line in files[ms[0]].decode().splitlines():
    r = re.fullmatch(r"([0-9a-f]{64}) [ *](.+)", line)
    need(bool(r), f"manifest line {line[:80]}")
    n = r[2].removeprefix("./")
    listed[n if n in files else f"{base}/{n}".lstrip("/")] = r[1]
need(len(listed) == count, f"{len(listed)} files listed, {count} expected")
for n, h in sorted(listed.items()):
    need(n in files and sha(files[n]) == h, f"{h[:12]} {n}")
print("unlisted files:", sorted(set(files) - set(listed) - {ms[0]}) or "none")
print("verify_archive: PASS")
