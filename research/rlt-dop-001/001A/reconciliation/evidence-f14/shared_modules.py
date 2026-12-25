import importlib.util,re
s=importlib.util.spec_from_file_location('p',__import__('sys').argv[1]);p=importlib.util.module_from_spec(s);s.loader.exec_module(p)
imp={('Decoy' if k=='other/Decoy' else 'Kr' if k=='krak/Kr' else k.replace('/','.')):re.findall(r'^import (\S+)',v,re.M) for k,v in p.LEAN.items() if k!='Decoy'}
imp['Cases.CThm2']=['Def','Cases.Capture']
imp={k.replace('x-y','«x-y»'):v for k,v in imp.items()}
direct={c:{m for m in f"{t[0]} {' '.join(str(t[6].get(k) or '') for k in p.MODULES)}".split()} for c,t in p.CASES.items()}
def clos(ms):
    seen=set();st=list(ms)
    while st:
        m=st.pop()
        if m in seen or m=='Lean': continue
        seen.add(m);st+=imp.get(m,[])
    return seen
shared={m for m in set().union(*direct.values())-{'Good'} if sum(m in u for u in direct.values())>1}
pre=clos(shared|{'Cases.Stale','Cases.CThm2','Good'})
use={c:clos(u) for c,u in direct.items()}
for m in sorted(set().union(*use.values())):
    cs=[c for c,u in use.items() if m in u]
    if len(cs)>1 and m not in pre: print('built by several parallel cases, not built before:',m,cs)
