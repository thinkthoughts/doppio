"""f15_planted_faults.py <doppio clone> <corrected folder of apply.sh> <start-test tools> <con-leche tests/e2e>, run in an empty scratch folder.
Builds four copies of Doppio, each wrong only where --work-gib is 65536 and a mapping is refused, and runs upstream's `cmdline` group and two
corrected ones on them: `order` swaps the two conditions and changes nothing else; `corrected` is the HC-001 patch. Scratch binaries; delete them afterwards."""
import hashlib, subprocess, shutil, os, sys
R,CORR,TOOLS,E2E=map(os.path.abspath,sys.argv[1:5]); O="_start__no_map:\n"; HEAD=O+"    cmpq $65536, %r12\n    jne _start__no_map_told\n"
def verdict(n): return HEAD+f"    movq ${n}, %rax\n    jmp _start__answer\n_start__no_map_told:\n"
SRC=open(R+"/checker/start-tests/run.py").read(); L=SRC.split("\n"); i=next(k for k,x in enumerate(L) if "big - (3 << 40)" in x)
assert "elif 2 * (n << 30) >= big" in L[i+3]                      # lines i..i+2 are the band, i+3..i+4 the strict branch
L[i:i+5]=[L[i+3].replace("elif","if"),L[i+4],L[i].replace("if","elif",1),L[i+1],L[i+2]]; open("order.py","w").write("\n".join(L))
V={"(pinned)":None,"M-verdict0":verdict(0),"M-verdict1":verdict(1),"M-verdict3":verdict(3),"M-message":HEAD+"    jmp _start__bad_number\n_start__no_map_told:\n"}
h=lambda b:hashlib.sha256(b).hexdigest()
for k,new in V.items():
    if new is None: exe=R+"/checker/bin/doppio"
    else:
        d="m-"+k; shutil.rmtree(d,ignore_errors=True); os.mkdir(d)
        a=subprocess.run(["git","-C",R,"archive","519cff12133ef034313107a7b46c8822be52f905","checker","tools"],capture_output=True,check=True).stdout
        subprocess.run(["tar","x","-C",d],input=a,check=True)
        p=d+"/checker/start/_start.s"; s=open(p).read(); assert s.count(O)==1; t=s.replace(O,new); open(p,"w").write(t)
        for m in ("SHA256SUMS","MANIFEST"):
            q=d+"/checker/start/"+m; x=open(q).read(); open(q,"w").write(x.replace(h(s.encode()),h(t.encode())))
        shutil.rmtree(k+".elf.made",ignore_errors=True)
        for x in (k+".elf",k+".elf.make.log"):
            if os.path.exists(x): os.remove(x)
        b=subprocess.run(["bash",d+"/checker/build-start.sh",d+"/checker/asm",os.path.abspath(k+".elf"),"--layout","none","--once"],capture_output=True,text=True); assert b.returncode==0,b.stdout[-400:]
        exe=os.path.abspath(k+".elf")
    for name,run in (("upstream",R+"/checker/start-tests/run.py"),("order","order.py"),("corrected",CORR+"/checker/start-tests/run.py")):
        o=f"o-{k}-{name}"; shutil.rmtree(o,ignore_errors=True)
        r=subprocess.run([sys.executable,"-I","-B",run,"--bin",exe,"--tools",TOOLS,"--exports",E2E,"--out",o,"--groups","cmdline","--seed","1","--jobs","2"],capture_output=True,text=True)
        open(o+".log","w").write(r.stdout+r.stderr); print(f"{k:12} {name:10} exit {r.returncode}  {r.stdout.strip().splitlines()[-1]}",flush=True)
