#!/usr/bin/env python3
"""limited.py --mem-gib M --floor-gib A --seconds S --record OUT.json -- COMMAND...

Runs COMMAND and watches the memory of all its descendants together (proportional share, Pss, every 2 s), the host's available memory, and the
time. At a limit the descendants are stopped. Ordinary user, Linux. A short peak between two readings can be missed.
Exit: the command's own status; 124 time limit, 125 memory limit of the run, 126 floor of the host. The record says which, and holds the peaks."""
import ctypes, json, os, signal, subprocess, sys, time
i = sys.argv.index("--"); o = dict(zip(sys.argv[1:i:2], sys.argv[2:i:2])); cmd = sys.argv[i + 1:]
ctypes.CDLL(None).prctl(36, 1, 0, 0, 0)                            # orphans of the command come back to this process


def family():
    kids = {}
    for p in os.listdir("/proc"):
        if p.isdigit():
            try: kids.setdefault(int(open(f"/proc/{p}/stat").read().rsplit(")", 1)[1].split()[1]), []).append(int(p))
            except (OSError, IndexError): pass
    out, todo = [], [os.getpid()]
    while todo: new = kids.get(todo.pop(), []); out += new; todo += new
    return out


def pss(p):
    try: return next(int(x.split()[1]) for x in open(f"/proc/{p}/smaps_rollup") if x.startswith("Pss:"))
    except (OSError, StopIteration): return 0


def stop(sig):
    for p in family():
        try: os.kill(p, sig)
        except OSError: pass


t0 = time.monotonic(); q = subprocess.Popen(cmd, stdin=subprocess.DEVNULL); why, peak, low = None, 0, 1 << 60
signal.signal(signal.SIGTERM, lambda *_: (stop(signal.SIGKILL), sys.exit(143))); signal.signal(signal.SIGINT, lambda *_: (stop(signal.SIGKILL), sys.exit(130)))
while q.poll() is None:
    use = sum(map(pss, family())); free = next(int(x.split()[1]) for x in open("/proc/meminfo") if x.startswith("MemAvailable")); peak, low = max(peak, use), min(low, free)
    why = "memory" if use > float(o["--mem-gib"]) * 1048576 else "floor" if free < float(o["--floor-gib"]) * 1048576 else "time" if time.monotonic() - t0 > float(o["--seconds"]) else None
    if why: stop(signal.SIGTERM); time.sleep(3); stop(signal.SIGKILL); q.wait(); break
    time.sleep(2)
rc = {"time": 124, "memory": 125, "floor": 126}.get(why, q.returncode if q.returncode >= 0 else 128 - q.returncode)
json.dump({"command": cmd, "limit_reached": why, "exit": rc, "seconds": round(time.monotonic() - t0, 1), "peak_memory_gib": round(peak / 1048576, 2), "lowest_available_gib": round(low / 1048576, 2), "limits": {k[2:]: float(v) for k, v in o.items() if k != "--record"}}, open(o["--record"], "x"), indent=1)
sys.exit(rc)
