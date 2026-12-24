import subprocess,re
H="struct Node { next: Option<ptr<Node>>, payload: u8, }\n"
D=lambda v:f"let OneBacking {{ allocation, raw }} = {v}; deallocate(allocation, raw);"
P="(keep: bool, first: OneBacking, second: OneBacking) -> OneBacking"
R0=f"fn choose{P} {{ if (keep) {{ {D('second')} return first; }} else {{ {D('first')} return second; }} }}\n"
def two(body): return f"fn main() -> unit {{ match try_allocate_one<Node>() {{ None => {{ unit }}, Some(first) => {{ match try_allocate_one<Node>() {{ None => {{ {D('first')} unit }}, Some(second) => {{ {body} unit }}, }} }}, }} }}\n"
C={}
C['early-return']=H+f"fn choose{P} {{ if (keep) {{ {D('second')} return first; }} {D('first')} second }}\n"+two("let picked = choose(usize(1) < usize(2), first, second); "+D('picked'))
C['nested']=H+f"fn choose{P} {{ if (keep) {{ if (usize(1) < usize(2)) {{ {D('second')} return first; }} else {{ {D('first')} return second; }} }} else {{ {D('first')} return second; }} }}\n"+two("let picked = choose(usize(1) < usize(2), first, second); "+D('picked'))
C['inline']=H+two(f"let picked = if (usize(1) < usize(2)) {{ {D('second')} first }} else {{ {D('first')} second }}; "+D('picked'))
C['forward']=H+R0+f"fn outer{P} {{ choose(keep, first, second) }}\n"+two("let picked = outer(usize(1) < usize(2), first, second); "+D('picked'))
def chain(n):
    s=H+R0+"fn main() -> unit { match try_allocate_one<Node>() { None => { unit }, Some(p0) => { "
    e=" } } }"
    for i in range(n):
        s+=f"match try_allocate_one<Node>() {{ None => {{ {D('p%d'%i)} unit }}, Some(n{i}) => {{ let p{i+1} = choose(usize(1) < usize(2), p{i}, n{i}); "; e=" }, }"+e
    return s+D(f'p{n}')+" unit"+e
def chain(n):
    def rest(i):
        if i==n: return D(f'p{n}')+" unit"
        return f"match try_allocate_one<Node>() {{ None => {{ {D('p%d'%i)} unit }}, Some(n{i}) => {{ let p{i+1} = choose(usize(1) < usize(2), p{i}, n{i}); {rest(i+1)} }}, }}"
    return H+R0+f"fn main() -> unit {{ match try_allocate_one<Node>() {{ None => {{ unit }}, Some(p0) => {{ {rest(0)} }}, }} }}\n"
for n in range(1,7): C[f'chain{n}']=chain(n)
import time
for k,s in C.items():
    f=f'/tmp/w/pos_{k}.nl';open(f,'w').write(s);o=[]
    for b in('/tmp/m9/newlangc','/tmp/w/supp'):
        t=time.time();p=subprocess.run([b,f],capture_output=True,text=True);dt=time.time()-t;q=subprocess.run([b,'--check',f],capture_output=True)
        o.append((q.returncode,p.returncode,sorted(set(re.findall(r'\[([A-Z][A-Z0-9-]+)\]:',p.stderr))),round(dt,2)))
    print(k,*o)
