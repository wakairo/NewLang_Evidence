# random nesting of a chooser inside expressions; 3rd class: one owner misuse. ASan compiler; no crash, and wrong ones refused.
import sys,random; sys.path.insert(0,'/home/user/w/arg'); from arg import *
seed,n,comp=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
def own(r,d):
    if d<=0 or r.random()<.35: return C
    k=r.randrange(5)
    if k<2: return f"idd({own(r,d-1)})"
    if k==2: return "outer(keep, first, second)"
    if k==3: return f"pick2({num(r,d-2,False)}, {own(r,d-1)})"
    return f"pick3({own(r,d-1)}, {num(r,d-2,False)})"
def num(r,d,o=False):
    if o:
        k=r.randrange(5)
        x=own(r,d-1)
        return [f"num({x})",f"(usize(1) + num({x}))",f"two(num({x}), {num(r,d-1)})",f"two({num(r,d-1)}, num({x}))",f"(match may({x}) {{ None => {{ usize(0) }}, Some(v) => {{ v }}, }})"][k]
    if d<=0: return r.choice(["usize(1)","usize(2)"])
    k=r.randrange(5)
    return [f"(if (keep) {{ {num(r,d-1)} }} else {{ {num(r,d-1)} }})",f"two({num(r,d-1)}, {num(r,d-1)})","nn(keep)","loop (i = usize(0)) { if (i < usize(3)) { continue(i + usize(1)); } else { break i; } }",f"(match Option<usize>::Some({num(r,d-1)}) {{ None => {{ usize(0) }}, Some(v) => {{ v }}, }})"][k].strip('()') if False else [f"if (keep) {{ {num(r,d-1)} }} else {{ {num(r,d-1)} }}",f"two({num(r,d-1)}, {num(r,d-1)})","nn(keep)","loop (i = usize(0)) { if (i < usize(3)) { continue(i + usize(1)); } else { break i; } }",f"match Option<usize>::Some({num(r,d-1)}) {{ None => {{ usize(0) }}, Some(v) => {{ v }}, }}"][k]
X="fn two(a: usize, b: usize) -> usize { if (a < b) { a } else { b } }\nfn pick2(n: usize, x: OneBacking) -> OneBacking { x }\nfn pick3(x: OneBacking, n: usize) -> OneBacking { x }\n"
def make(i):
    r=random.Random(seed*1000003+i)
    k=r.randrange(6); d=r.randrange(1,5)
    F['r']=[f"drop1({own(r,d)});",f"drop2({num(r,d-1)}, {own(r,d)});",f"drop3({own(r,d)}, {num(r,d-1)});",f"let h = Hold {{ m: {num(r,d,True)}, n: {num(r,d-1)} }};",f"let z = {num(r,d,True)};",f"let q = {own(r,d)}; {release('q')}"][k].replace("(usize(1) + ","(usize(1) + ")
    bad=r.random()<.4
    global_text=prog('r',again(r.choice(['first','second'])) if bad else '')
    if 'outer(' in F['r']: global_text=global_text.replace("fn step(",O.split('\n')[0]+"\nfn step(")
    return global_text.replace("fn step(",X+"fn step(",1),bad
from collections import Counter
os.makedirs(f'/home/user/w/arg/r',exist_ok=True)
T=[make(i) for i in range(n)]
def go(i):
    t,bad=T[i]; p=f'/home/user/w/arg/r/{seed}-{i}.nl'; open(p,'w').write(t)
    a=subprocess.run([comp,p],capture_output=True,text=True)
    s=re.search(r'Sanitizer|runtime error',a.stderr) or a.returncode<0; q=re.search(r'\[([A-Z][A-Z0-9-]+)\]',a.stderr)
    v='CRASH' if s else 'accept' if a.returncode==0 else f"{a.returncode} {q and q[1]}"
    if v!='CRASH' and not(bad and v=='accept'): os.remove(p)
    return ('bad' if bad else 'good',v)
with ThreadPoolExecutor(3) as ex: c=Counter(ex.map(go,range(n)))
for k,v in sorted(c.items()): print(*k,v)
