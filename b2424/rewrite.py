"""Apply one meaning-preserving rewrite at a time and compare outcomes.
usage: rewrite.py NEWLANGC REPO LIST   (LIST: repository-relative .nl paths)
Renames are injective by spelling. C is compared byte for byte, then after
renumbering generated identifiers in order of first appearance."""
import tempfile,re,subprocess,sys,os,collections,hashlib
from concurrent.futures import ThreadPoolExecutor
NL,REPO,LIST=sys.argv[1:4]
NL=os.path.abspath(NL); LIST=os.path.abspath(LIST); TMP=tempfile.mkdtemp(); os.chdir(REPO)
TOK=re.compile(r'//[^\n]*|[A-Za-z_][A-Za-z0-9_]*|\s+|::|->|.',re.S)
KEEP=set('allocation raw owned_ptr owned_allocation owned_domain main unit None Some Ok Err s'.split())
def toks(t): return TOK.findall(t)
def run(t):
    p=TMP+'/%s.nl'%hashlib.sha1(t.encode()).hexdigest()[:16]
    open(p,'w').write(t)
    def one(a):
        q=subprocess.run([NL]+a+[p],capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',q.stderr); return q,m and m.group(1)
    q,c=one(['--check'])
    if q.returncode: return ('CHECK',q.returncode,c),None
    q,c=one([])
    if q.returncode: return ('C17',q.returncode,c),None
    return ('OK',0,None),q.stdout
def rename(t,names,f):
    names=[n for n in names if n not in KEEP]
    m={n:f(n) for n in names}
    return ''.join(m.get(x,x) for x in toks(t)) if m else None
def decls(t):
    # split toplevel by brace depth
    out=[];d=0;cur=''
    for x in toks(t):
        cur+=x
        if x=='{': d+=1
        elif x=='}':
            d-=1
            if d==0: out.append(cur.strip()); cur=''
    return out,cur
def structs(t): return re.findall(r'\bstruct\s+(\w+)\s*\{([^}]*)\}',t)
def variants(t):
    fields=set();types=set()
    for n,b in structs(t):
        types.add(n); fields|=set(re.findall(r'(\w+)\s*:',b))
    funcs=set(re.findall(r'\bfn\s+(\w+)',t))-{'main'}
    loc=set(re.findall(r'\blet\s+(\w+)\s*(?:=|:)',t))|set(re.findall(r'\|\s*(\w+)\s*\|',t))|set(re.findall(r'\bSome\((\w+)\)\s*=>',t))
    for p in re.findall(r'\bfn\s+\w+\s*\(([^)]*)\)',t): loc|=set(re.findall(r'(\w+)\s*:',p))
    loc-=fields|types|funcs
    V={}
    V['local']=rename(t,loc,lambda n:n+'_q')
    V['field']=rename(t,fields-loc,lambda n:n+'_q')
    V['type']=rename(t,types,lambda n:n+'Q')
    fs=sorted(funcs); 
    if fs:
        V['func-suffix']=rename(t,fs,lambda n:n+'_q')
        m={n:'f%03d_x'%(len(fs)-i) for i,n in enumerate(fs)}
        V['func-reverse-order']=rename(t,fs,lambda n:m[n])
        V['func-after-main']=rename(t,fs,lambda n:'z_'+n)
    ds,rest=decls(t)
    if len(ds)>1: V['decl-reverse']='\n'.join(reversed(ds))+'\n'
    V['add-fn-aa']=t+'\nfn aa_unused(v: u8) -> u8 { v }\n'
    V['add-fn-zz']=t+'\nfn zz_unused(v: u8) -> u8 { v }\n'
    V['add-copy2u8']=t+'\nstruct Extra { p: u8, q: u8 }\n'
    V['add-copy3']=t+'\nstruct Extra { p: usize, q: u8, r: bool }\n'
    V['add-sum']=t+'\nsum Extra { One(u8), Two }\n'
    V['add-rec']=t+'\nstruct Extra { link: Option<ptr<Extra>>, w: u8 }\n'
    def swap(m):
        parts=[p.strip() for p in m.group(2).split(',') if p.strip()]
        return 'struct %s { %s }'%(m.group(1),', '.join(parts[-1:]+parts[:-1])) if 'Option<ptr<' in m.group(2) else m.group(0)
    V['payload-first']=re.sub(r'\bstruct\s+(\w+)\s*\{([^}]*)\}',swap,t)
    m=re.search(r'\bfn\s+main\s*\(\s*\)\s*->\s*unit\b',t)
    if m: V['extract-main']=t[:m.start()]+'fn run_all() -> unit'+t[m.end():]+'\nfn main() -> unit { run_all() }\n'
    if re.search(r':\s*u8\(\d+\)',t):
        V['extract-literal']=re.sub(r'(\bpayload|\btag|\bvalue|\w+)(\s*:\s*)u8\((\d+)\)',lambda m:m.group(1)+m.group(2)+'lit_%s()'%m.group(3),t,count=1)
        k=re.search(r'lit_(\d+)\(\)',V['extract-literal']).group(1)
        V['extract-literal']+='\nfn lit_%s() -> u8 { u8(%s) }\n'%(k,k)
    return {k:v for k,v in V.items() if v}
def norm(c):
    m={}
    return re.sub(r'\b[A-Za-z_]\w*\d\w*\b',lambda x:m.setdefault(x.group(0),re.sub(r'\d+','',x.group(0))+'#%d'%len(m)),c)
def same(a,b):
    if a is None or b is None: return 'no-C'
    return 'same-C' if a==b else 'same-C-renumbered' if norm(a)==norm(b) else 'diff-C'
def work(f):
    t=open(f).read(); b,c=run(t); out=[]
    for k,v in variants(t).items():
        r,c2=run(v); out.append((k,f,b,r,same(c,c2)))
    return out
if __name__=='__main__':
    fs=[l.split()[0] for l in open(LIST)]
    with ThreadPoolExecutor(4) as e: res=[x for r in e.map(work,fs) for x in r]
    S=collections.defaultdict(collections.Counter)
    for k,f,b,r,s in res:
        cls=('keepOK-'+s if r[0]=='OK' else 'LOST:%s:%s'%(r[0],r[2])) if b[0]=='OK' else ('same-reject' if r==b else 'reject-changed:%s->%s'%(b[2],r[2]))
        S[(k,b[0])][cls]+=1
        print(k,f,b,r,s,sep='\t')
    for k in sorted(S): print(k,dict(S[k].most_common(9)),file=sys.stderr)
