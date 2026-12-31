"""ingestion_probes.py <new folder>: feeds synthetic replay archives to the unmodified dopv.py of candidate 4c580b2c and records its answer.
The archives are made here, hold invented text and are no evidence about Doppio. Exploratory: written before Amendment 002 is approved."""
import sys, os, io, json, tarfile, hashlib, traceback, subprocess
HC=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode=True
sys.path.insert(0,HC+"/harness"); import dopv
from dopv import PINS, REG
sha=lambda b:hashlib.sha256(b).hexdigest()
EV=HC+"/evidence/developer/reuse/five"; OUT=os.path.abspath(sys.argv[1]); os.makedirs(OUT); n=0
EXP="a"*64
def env(script=PINS["replay_script"],mode="start fresh=0",extra="rehearsal=no",commit="0"*40): return f"harness commit {commit}\nscript {script}\nmode {mode} {extra}\n"
def log(d=PINS["binary"],exp=EXP,k8="0",end="CHECKED: Doppio.sound, and the additional theorem Doppio.safe (built from nothing; axioms Classical.choice Quot.sound propext; its export accepted by con-leche and by Doppio)"):
    return (f"check: 3 statement: Doppio.sound : {dopv.STATEMENT}{d}\ncheck: 4 export: Doppio.sound, Doppio.safe and everything they rest on: 9 declarations, 9 bytes, sha256 {exp}, 1 s; axioms: x\n"
            + (f"check: 8 Lean kernel on the export: exit {k8}, 1 s\n" if k8 is not None else "") + end+"\n")
def inv(**k): return json.dumps({"sha256":EXP,"axioms":REG["axioms"],"targets_found":REG["targets"],"targets_missing":[],"prelude_missing":[],**k})
ALL=[("A5","PASS",1),("A4","PASS",1),("A6f","PASS",1),("A6d","PASS",1),("A4-doppio-self-check","PASS",1),("UPSTREAM","PASS",1)]
def make(gates=ALL,files=None,raw=None,man=None,extra=None):
    global n; n+=1
    f={"gates.tsv":"".join(f"{g}\t{s}\ttext\tattempt {k}\n" for g,s,k in gates),"attempt-1/environment.txt":env(),"attempt-1/export-inventory.json":inv(),"attempt-1/check-1.log":log()}
    f.update(files or {}); f={k:v for k,v in f.items() if v is not None}
    m=man(f) if man else "".join(f"{sha(v.encode())}  ./{k}\n" for k,v in f.items())
    buf=io.BytesIO()
    with tarfile.open(fileobj=buf,mode="w:gz") as t:
        for k,v in [*f.items(),("MANIFEST.sha256",m),*(extra or [])]:
            i=tarfile.TarInfo("evidence/"+k); i.size=len(v.encode()); t.addfile(i,io.BytesIO(v.encode()))
    p=f"{OUT}/a{n}.tar.gz"; open(p,"wb").write(buf.getvalue()); return p
res=[]
def probe(id,what,p,ideal):
    try:
        r=dopv.assess(EV,p,sha(open(p,"rb").read())); c=r["categories"]; got=dict(exit=r["exit"],PROOF=c["PROOF"]["result"],CORR=c["CORRESPONDENCE"]["result"],why=c["PROOF"]["reasons"])
    except Exception as x: got=dict(crash=f"{type(x).__name__}: {x}")
    res.append(dict(id=id,what=what,ideal=ideal,**got)); print(id,"|",what,"|",got,"| wanted",ideal)
g=lambda *x:list(x)
probe("R0","four-file synthetic archive, no raw records beside it",make(),"INCONCLUSIVE")
probe("R1","A5 gate PASS, but the log says the Lean kernel exited 1",make(files={"attempt-1/check-1.log":log(k8="1")}),"FAIL")
probe("R2","A5 gate PASS, log holds no step 8",make(files={"attempt-1/check-1.log":log(k8=None)}),"INCONCLUSIVE")
probe("R3","attempt 1: A5 DEVIATION, A4 DEVIATION; attempt 2: A4 PASS, A5 NOT_RUN",make(gates=[("A5","DEVIATION",1),("A4","DEVIATION",1),("UPSTREAM","PASS",1),("A5","NOT_RUN",2),("A4","PASS",2),("UPSTREAM","PASS",2)],files={"attempt-2/environment.txt":env(mode="resume fresh=1"),"attempt-2/export-inventory.json":inv(),"attempt-2/check-1.log":log(k8=None),"attempt-1/check-1.log":log(k8="1",end="FAILED")}),"FAIL or INCONCLUSIVE")
probe("R4","UPSTREAM PASS only from attempt 1; A4 PASS in attempt 2 (snapshot before the end)",make(gates=[("A4","NOT_RUN",1),("UPSTREAM","PASS",1),("A5","PASS",2),("A4","PASS",2)],files={"attempt-2/environment.txt":env(mode="resume fresh=1"),"attempt-2/export-inventory.json":inv(),"attempt-2/check-1.log":log()}),"INCONCLUSIVE")
probe("R5","inventory read another export than check.sh checked",make(files={"attempt-1/export-inventory.json":inv(sha256="b"*64)}),"INCONCLUSIVE")
probe("R6","Doppio's self-check and A6f DEVIATION",make(gates=[("A5","PASS",1),("A4","PASS",1),("A6f","DEVIATION",1),("A4-doppio-self-check","DEVIATION",1),("UPSTREAM","PASS",1)]),"INCONCLUSIVE, named")
probe("R7","A5 status unknown word",make(gates=[("A5","GARBAGE",1),("A4","PASS",1),("UPSTREAM","PASS",1)]),"INCONCLUSIVE")
probe("R8","environment lacks the mode/rehearsal line",make(files={"attempt-1/environment.txt":f"script {PINS['replay_script']}\n"}),"INCONCLUSIVE")
probe("R9","inventory lists missing targets and prelude",make(files={"attempt-1/export-inventory.json":inv(targets_missing=["Doppio.safe"],prelude_missing=["Nat"])}),"INCONCLUSIVE")
probe("R10","one file listed twice in the manifest, once with a wrong digest",make(man=lambda f:"0"*64+"  ./gates.tsv\n"+"".join(f"{sha(v.encode())}  ./{k}\n" for k,v in f.items())),"INCONCLUSIVE")
probe("R11","form feed in a gate text starts a second row",make(files={"gates.tsv":"A5\tPASS\tx\tattempt 1\nA4\tDEVIATION\tFAILED\x0cA4\tPASS\tx\tattempt 1\nUPSTREAM\tPASS\tx\tattempt 1\n"}),"FAIL")
probe("R12","replay harness commit unknown (all zeros)",make(files={"attempt-1/environment.txt":env(commit="0"*40)}),"INCONCLUSIVE")
probe("R13","inventory is a JSON list",make(files={"attempt-1/export-inventory.json":"[]"}),"INCONCLUSIVE, no crash")
probe("R14","resumed after check: log in attempt 1, A4 in attempt 2 (legitimate, build from nothing)",make(gates=[("A5","PASS",1),("UPSTREAM","PASS",1),("A4","PASS",2),("UPSTREAM","PASS",2)],files={"attempt-2/environment.txt":env(mode="resume fresh=0"),"attempt-2/export-inventory.json":inv(),"attempt-1/export-inventory.json":None}),"PASS (control)")
json.dump(res,open(OUT+"/probe.json","w"),indent=1)
