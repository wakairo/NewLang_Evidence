"""Authoring aid: checks every function together with only what it calls."""
import re,sys,subprocess,pathlib,concurrent.futures as cf
src=pathlib.Path(sys.argv[1]).read_text(); cc=sys.argv[2]; mode=sys.argv[3] if len(sys.argv)>3 else 'each'
items=re.split(r'(?m)^(?=(?:fn|struct|sum) )',src)
types=[x for x in items if not x.startswith('fn ')]; fns={}
for x in items:
    m=re.match(r'fn (\w+)',x)
    if m: fns[m.group(1)]=x
def closure(n):
    seen=[];todo=[n]
    while todo:
        a=todo.pop()
        if a in seen: continue
        seen.append(a)
        todo+=[c for c in re.findall(r'\b(\w+)\(',fns[a]) if c in fns and c not in seen]
    return seen
def run(n):
    d=pathlib.Path('/tmp/slices'); d.mkdir(exist_ok=True); names=closure(n); p=d/(n+'.nl')
    t=''.join(types)+''.join(fns[k] for k in fns if k in names)+('' if n=='main' else 'fn main() -> unit { unit }\n')
    p.write_text(t)
    try: r=subprocess.run([cc,'--check',str(p)],capture_output=True,text=True,timeout=100)
    except subprocess.TimeoutExpired: return n,len(names),'TIMEOUT',''
    m=re.search(r':(\d+):(\d+)',r.stderr+r.stdout); ln=''
    if r.returncode and m: ln=t.split('\n')[int(m.group(1))-1].strip()
    return n,len(names),r.returncode,(r.stderr+r.stdout).split('nl:',1)[-1].strip()[:170]+' || '+ln[:110]
with cf.ThreadPoolExecutor(3) as ex:
    res=list(ex.map(run,fns))
bad=[x for x in res if x[2]!=0]
print(len(res),'functions',len(bad),'refused')
seen=set()
for x in bad:
    if x[3] in seen and mode!='all': continue
    k=x[3].split(' || ')[-1]
    if k in seen: continue
    seen.add(k); print(x)
