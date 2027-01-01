import sys; sys.dont_write_bytecode=True; sys.path.insert(0,"harness"); import dopv,hashlib,glob,re,tarfile
ps=sorted(glob.glob(sys.argv[1]+"/a*.tar.gz"),key=lambda p:int(re.findall(r"a(\d+)\.",p)[0])); n=0
for i,p in enumerate(ps):
    raw=open(p,"rb").read(); m=tarfile.open(p).extractfile("evidence/MANIFEST.sha256").read(); h=lambda b:hashlib.sha256(b).hexdigest()
    row=f"x-final.tar.gz\t{h(raw)}\t{h(m)}\t{m.decode().count(chr(10))}\n"
    for mode in (False,True):
        from fixture import Fixture
        r=dopv.assess("evidence/developer/reuse/five",p,row,"probe",pin=Fixture(dopv.REG).pin,fixture=mode); n+=r["categories"]["PROOF"]["result"]=="PASS"; print(f"R{i}","fixture mode" if mode else "command-line mode",r["categories"]["PROOF"]["result"],"exit",r["exit"],",".join(dict.fromkeys(r["replay_archive"]["findings"])))
print("archives",len(ps),"false PASS",n)
