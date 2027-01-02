"""apart.py NEW WHOLE.tsv SETS CORPUS [--list]: the programs that --check accepts and the emission of C does not (from whole.py run), grouped by what the emission says and by how C was asked for."""
import sys,os,re,subprocess,tempfile,pathlib,collections
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'cycle21-sets')); import five as F
N,W,S,K=sys.argv[1:5]; N=os.path.abspath(N); K0={tuple(t[:2]) for l in open(W) if (t:=l.rstrip('\n').split('\t'))[10]=='0' and t[11]!='-' and t[11][0]!='0'}
def one(r):
    g,n,a,b,p=r; s=open(p).read(); lib='export(c)' in s or 'extern(c)' in s
    with tempfile.TemporaryDirectory() as d:
        open(d+'/e.h','w').close(); main=bool(re.search(r'\bfn main\(',s)); q=subprocess.run([N,'--emit-c-library','lib',*(['--c-header','e.h'] if 'extern(c)' in s else []),str(p)] if lib else [N,'--emit-c17-to','o.c',str(p)],cwd=d,capture_output=True,text=True)
    m=re.search(r'\[([A-Z0-9-]+)\]: ?(.*)',q.stderr); return g,n,'library' if lib else 'program',('main' if main else 'no main')+(' extern' if 'extern(c)' in s else '')+(' export' if 'export(c)' in s else ''),q.returncode,(m[1]+': '+m[2]) if m else q.stderr.strip()[:200],str(p)
R=[*ThreadPoolExecutor(4).map(one,[r for r in F.rows(S,K) if tuple(r[:2]) in K0])]; C=collections.defaultdict(list); [C[x[2:6]].append(x) for x in R]
print(len(R))
for k,v in sorted(C.items(),key=lambda x:-len(x[1])): print(len(v),*k,'|',dict(collections.Counter(x[0] for x in v)),v[0][1],v[0][6] if '--list' in sys.argv else '')
# for those with no entry: the functions themselves. Each source gets a main (and so an entry); then each function gets export(c) where its types allow it, and C is asked for again.
def given(x):
    s=open(x[6]).read(); out=[]; ext='extern(c)' in s
    with tempfile.TemporaryDirectory() as d:
        open(d+'/e.h','w').close(); run=lambda t,*a:(open(d+'/a.nl','w').write(t),subprocess.run([N,*a,'a.nl'],cwd=d,capture_output=True,text=True))[1]; why=lambda q:(re.search(r'\[([A-Z0-9-]+)\]',q.stderr) or [0,'-'])[1]
        m=s+'\nfn main() -> unit { unit }\n'; q=run(m,'--emit-c17-to','o.c') if not ext else None
        out.append('-' if ext else 'C' if q.returncode==0 else why(q))
        t=s; n=0; no=[]
        for f in re.findall(r'^\s*fn (\w+)',s,re.M):
            u=re.sub(rf'^(\s*)fn {f}\b',rf'\1export(c) fn {f}',t,count=1,flags=re.M); q=run(u,'--check')
            if q.returncode==0: t=u; n+=1
            else: no.append(why(q))
        q=run(t,'--emit-c-library','l',*(['--c-header','e.h'] if ext else [])) if n else None
        out+=[('C' if q.returncode==0 else 'NO C '+why(q)+q.stderr[:200]) if n else 'nothing can be exported '+str(sorted(set(no)))]
    return tuple(out),x
if '--given' in sys.argv:
    D=collections.defaultdict(list); [D[k].append(x[6]) for k,x in ThreadPoolExecutor(4).map(given,[r for r in R if r[3].startswith('no main')])]
    print('\nwith a main | with export(c)'); [print(len(v),*k,v[:3] if '--list' in sys.argv else '') for k,v in sorted(D.items(),key=lambda x:-len(x[1]))]
# and those whose types cannot be exported: a main that makes a value of every type and calls every function
class No(Exception): pass
def split(t):
    out=['']; d=0
    for c in t: d+=(c in '<({')-(c in '>)}'); out.append('') if c==',' and d==0 else out.__setitem__(-1,out[-1]+c)
    return [x.strip() for x in out if x.strip()]
def called(s):
    st={m[1]:[p.split(':',1) for p in split(m[2])] for m in re.finditer(r'struct (\w+) \{([^}]*)\}',s)}; su={m[1]:split(m[2]) for m in re.finditer(r'sum (\w+) \{([^}]*)\}',s)}; body=''; k=0; given=[]; E=set(re.findall(r'extern\(c\) type (\w+)',s))
    def val(t):   # an expression of a Copy or plain type
        t=t.strip()
        if re.fullmatch(r'[ui](8|16|32|64|size)',t): return f'{t}(1)'
        if t=='bool': return 'true'
        if t=='unit': return 'unit'
        if t[:7]=='Option<': return f'{t}::None'
        m=re.fullmatch(r'Array<(.*), ?(\d+)>',t)
        if m: return f'{t} {{ '+', '.join([val(m[1])]*int(m[2]))+' }'
        if t in st: return f'{t} {{ '+', '.join(f'{a.strip()}: {val(b)}' for a,b in st[t])+' }'
        if t in su: v=next((v for v in su[t] if '(' not in v),None) or su[t][0]; m=re.fullmatch(r'(\w+)\((.*)\)',v); return f'{t}::{v}' if not m else f'{t}::{m[1]}({val(m[2])})'
        raise No(t)
    def drop(z,t):   # an owner that came back
        if t.startswith('HeapArray'): return f'release_heap({z}); '
        if t in su and 'HeapArray' in str(su[t]): return f'match {z} {{ '+' '.join(f'{v} => {{ unit }},' if '(' not in v else f'{v[:v.index("(")]}(w) => {{ {"release_heap(w)" if "HeapArray" in v else "unit"} }},' for v in su[t])+' }; '
        return ''
    for m in re.finditer(r'^\s*fn (\w+)\(([^)]*)\)(?: -> ([^{]*))?',s,re.M):
        if m[1]=='main': continue
        k+=1; pre=''; a=[]; op=''; cl=''
        for j,p in enumerate(split(m[2])):
            t=p.split(':',1)[1].strip(); q=re.fullmatch(r'(span|ref)<(read|write), ?(.*)>',t); h=re.fullmatch(r'HeapArray<(.*)>',t)
            if q and q[3] in E: given.append(f'nonnull o{k}_{j}: {t}'); a.append(f'o{k}_{j}')
            elif q: v=f'q{k}_{j}'; pre+=f'let {v} = '+(f'Array<{q[3]},4> {{ {", ".join([val(q[3])]*4)} }}' if q[1]=='span' else val(q[3]))+'; '; op+=f'loan_{q[2]}({v}) {{ |r{k}_{j}| '; cl+=' }'; a.append(f'array_span(r{k}_{j})' if q[1]=='span' else f'r{k}_{j}')
            elif h: v=f'q{k}_{j}'; pre+=f'let {v} = match try_heap_array<{h[1]}>(usize(4)) {{ None => {{ return unit; }}, Some(o) => {{ o }}, }}; '; a.append(v)
            else: a.append(val(t))
        body+=f'    {{ {pre}{op}let z{k} = {m[1]}({", ".join(a)}); {drop(f"z{k}",(m[3] or "").strip())}unit{cl} }};\n'
    return s+'\n'+(f'export(c) fn start({", ".join(given)}) -> unit {{\n' if 'extern(c)' in s else 'fn main() -> unit {\n')+body+'    unit\n}\n'
def fourth(x):
    s=open(x[6]).read()
    try: t=called(s)
    except No as e: return 'no value for '+str(e),x
    with tempfile.TemporaryDirectory() as d:
        open(d+'/a.nl','w').write(t); open(d+'/e.h','w').close(); q=subprocess.run([N,'--check','a.nl'],cwd=d,capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]: ?(.*)',q.stderr)
        if q.returncode: return 'the call is refused '+(m[1]+' '+m[2][:60] if m else ''),x
        q=subprocess.run([N,'--emit-c-library','l','a.nl','--c-header','e.h'] if 'extern(c)' in s else [N,'--emit-c17-to','o.c','a.nl'],cwd=d,capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]: ?(.*)',q.stderr); return 'C' if q.returncode==0 else 'NO C '+(m[1]+' '+m[2][:80] if m else q.stderr[:100]),x
if '--called' in sys.argv:
    D=collections.defaultdict(list); [D[k].append(x[6]) for k,x in ThreadPoolExecutor(4).map(fourth,[r for r in R if r[3].startswith('no main')])]
    print('\na main that calls every function'); [print(len(v),k,v[:2] if '--list' in sys.argv else '') for k,v in sorted(D.items(),key=lambda x:-len(x[1]))]
