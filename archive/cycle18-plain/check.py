"""check.py NAME... : runs each program in the interpreter against its reference."""
import sys,random,importlib.util,pathlib,time
from pank import *
def same(got,want): return want is None or (len(got)==len(want) and all(w is None or g==w for g,w in zip(got,want)))
def load(f):
    s=importlib.util.spec_from_file_location(f.stem,f); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
def one(nl,runner=None,quiet=False):
    try: p=Program(nl.read_text())
    except Bad as e: return f'{nl.stem}: form: {e}'
    m=load(nl.with_suffix('.py')); n=0
    for name,args,res,outs in m.cases(random.Random(18)):
        try: r,o=interpret(p,name,args)
        except Trap as e: return f'{nl.stem}: {name}{args}: {e}'[:900]
        bad=(r==res[1]) if isinstance(res,tuple) else (res is not None and r!=res)
        if bad or not all(same(a,b) for a,b in zip(o,outs)): return f'{nl.stem}: {name}{args}: got {r} {o}, want {res} {outs}'[:1500]
        n+=1
    return n,len(nl.read_text().splitlines()),p.unrun()
if __name__=='__main__':
    for a in sys.argv[1:]:
        t=time.time(); r=one(pathlib.Path(a)); print(a,r,f'{time.time()-t:.1f}s')
