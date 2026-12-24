"""Random callees that choose, change links and mostly put them back; the caller repeats them, ends a node and follows
links. The oracle runs every combination of the choices. usage: close93.py COMPILER N SEED [native]"""
import random,sys,os,subprocess,re,collections,tempfile,itertools
from concurrent.futures import ThreadPoolExecutor
O='Option<ptr<Node>>'; ST='s: ref<read,LifetimeDomain>'
HEAD=f'''struct Node {{ next: {O}, prev: {O}, key: u8 }}
fn chance() -> bool {{ match try_allocate_one<u8>() {{ None => {{ false }}, Some(bundle) => {{ let OneBacking {{ allocation, raw }} = bundle; deallocate(allocation, raw); true }}, }} }}
fn gnext(n: ptr<Node>, {ST}) -> {O} {{ let r = ref_from_ptr(read, n, s); read(r@next) }}
fn gprev(n: ptr<Node>, {ST}) -> {O} {{ let r = ref_from_ptr(read, n, s); read(r@prev) }}
fn snext(n: ptr<Node>, v: {O}, {ST}) -> unit {{ let w = ref_from_ptr(write, n, s); let o = replace(w@next, v); unit }}
fn sprev(n: ptr<Node>, v: {O}, {ST}) -> unit {{ let w = ref_from_ptr(write, n, s); let o = replace(w@prev, v); unit }}
fn touch(n: ptr<Node>, {ST}) -> unit {{ let r = ref_from_ptr(read, n, s); let k = read(r@key); unit }}
'''
N=4
class S(Exception): pass
def gen(r):
    fs=[]; bias=[]
    for f in range(r.randint(1,2)):
        ops=[]; saved=[]
        for _ in range(r.choice([0,0,1,2,3])):
            k=r.random(); x=r.randrange(N); fl=r.choice(['next','prev']); on=r.choice([None,0,0,1,'n0'])
            v=r.choice([None,None]+list(range(N)))
            if k<.35:
                ops.append(('save',len(saved),x,fl)); saved.append((x,fl)); ops.append(('set',on,x,fl,v))
            elif k<.55: ops.append(('set',on,x,fl,v))
            elif k<.75: ops.append(('via',on,x,fl,r.choice(['next','prev']),v))
            elif k<.85: ops.append(('viacut',x,fl,r.choice(['next','prev'])))
            else: ops.append(('touch',on,x,fl))
        for _ in range(r.randint(1,2)):
            x,y=r.sample(range(N),2); on=r.choice([0,0,1]); u=[]
            sv=r.random()<.5; val=None
            if sv: ops.append(('save',len(saved),x,'next')); saved.append((x,'next'))
            ops.append(('pair',on,x,y,r.choice(['next','next','next','prev'])))
            if r.random()<.3: ops.append(('touch',None,x,'next'))
            u=[('via',None,y,'prev','next',r.choice([None,None,None,r.randrange(N)])),('set',None,y,'prev',None)]
            if sv: u=[('back',on,len(saved)-1,x,'next'),('set',None,y,'prev',None)]
            if r.random()<.25: u[0]=u[0][:1]+(r.choice([0,1,0,1]),)+u[0][2:]
            if r.random()<.12: u.pop(r.randrange(2))
            ops+=u; bias.append((x,y))
        for i,(x,fl) in reversed(list(enumerate(saved))):
            if r.random()<.9: ops.append(('back',r.choice([None,None,0,1]),i,x,fl))
        fs.append(ops)
    m=[]
    for _ in range(r.randint(0,4)): m.append(('set',r.choice([None,None,0]),r.randrange(N),r.choice(['next','prev']),r.choice([None]+list(range(N)))))
    rep=r.choice([1,2,6,9]); f=r.randrange(len(fs)); arg=lambda:(r.randrange(2),r.randrange(2))
    a=arg()
    for _ in range(rep): m.append(('call',f)+a)
    if r.random()<.4: m.append(('call',r.randrange(len(fs)))+arg())
    x,d=r.choice(bias)
    if r.random()<.5:
        for x in range(N):
            for fl in ('next','prev'):
                if r.random()<.25: m.append(('set',None,x,fl,None))
    m.append(('free',d)); m.append(('touch',None,x,'next')); al=[i for i in range(N) if i!=d]
    for _ in range(r.randint(1,4)): m.append(('touch',None,r.choice(al),r.choice(['next','prev'])))
    return fs,m
def cond(on,p): return on is None or (p[on] if on!='n0' else not p[0])
def run(prog,picks):
    fs,m=prog; L={(x,f):None for x in range(N) for f in ('next','prev')}; live=set(range(N))
    def step(o,p,sv):
        t=o[0]
        def at(x):
            if x not in live: raise S()
        if t=='save': at(o[2]); sv[o[1]]=L[o[2],o[3]]
        elif t=='set':
            if cond(o[1],p): at(o[2]); L[o[2],o[3]]=o[4]
        elif t=='pair':
            if cond(o[1],p): at(o[2]); at(o[3]); L[o[2],'next']=o[3]; L[o[3],'prev']=o[2]
        elif t=='via':
            if cond(o[1],p):
                at(o[2]); q=L[o[2],o[3]]
                if q is not None: at(q); L[q,o[4]]=o[5]
        elif t=='viacut':
            at(o[1]); q=L[o[1],o[2]]
            if q is not None: at(q); L[q,o[3]]=None
        elif t=='back':
            if cond(o[1],p): at(o[3]); L[o[3],o[4]]=sv[o[2]]
        elif t=='touch':
            if cond(o[1],p):
                at(o[2]); q=L[o[2],o[3]]
                if q is not None: at(q)
        elif t=='free': live.discard(o[1])
        elif t=='call':
            sv2={}
            for z in fs[o[1]]: step(z,(p[o[2]],p[o[3]]),sv2)
    try:
        for o in m: step(o,picks,{})
    except S: return False
    return True
def text(prog):
    fs,m=prog
    V=lambda v:O+'::None' if v is None else f'{O}::Some(n{v})'
    def st(o,c,n):
        t=o[0]
        def w(on,x): return x if on is None else f"if ({'c0' if on=='n0' and 0 else c[0 if on=='n0' else on]}) {{ {'unit' if on=='n0' else x} }} else {{ {x if on=='n0' else 'unit'} }}"
        if t=='save': return f'let sv{o[1]} = g{o[3]}(n{o[2]}, s);'
        if t=='set': return w(o[1],f's{o[3]}(n{o[2]}, {V(o[4])}, s)')+';'
        if t=='pair': return w(o[1],f'snext(n{o[2]}, {V(o[3])}, s); sprev(n{o[3]}, {V(o[2])}, s)')+';'
        if t=='via': return w(o[1],f'match g{o[3]}(n{o[2]}, s) {{ None => {{ unit }}, Some(q) => {{ s{o[4]}(q, {V(o[5])}, s) }}, }}')+';'
        if t=='viacut': return f'match g{o[2]}(n{o[1]}, s) {{ None => {{ unit }}, Some(q) => {{ s{o[3]}(q, {O}::None, s) }}, }};'
        if t=='back': return w(o[1],f's{o[4]}(n{o[3]}, sv{o[2]}, s)')+';'
        if t=='touch': return w(o[1],f'match g{o[3]}(n{o[2]}, s) {{ None => {{ unit }}, Some(q) => {{ touch(q, s) }}, }}')+';'
        if t=='call': return f"f{o[1]}(pick{o[2]}, pick{o[3]}, {', '.join(f'n{i}' for i in range(N))}, s);"
    out=HEAD; P=', '.join(f'n{i}: ptr<Node>' for i in range(N))
    for i,ops in enumerate(fs): out+=f"fn f{i}(c0: bool, c1: bool, {P}, {ST}) -> unit {{\n"+'\n'.join('  '+st(o,('c0','c1'),0) for o in ops)+'\n  unit\n}\n'
    for i in range(N): out+=f'struct Ow{i} {{ al{i}: Allocation, rw{i}: Storage }}\nfn own{i}(b: OneBacking) -> Ow{i} {{ let OneBacking {{ allocation, raw }} = b; Ow{i} {{ al{i}: allocation, rw{i}: raw }} }}\n'
    b='let pick0 = chance();\nlet pick1 = chance();\n'
    for i in range(N):
        back=''.join(f'{{ let OneBacking {{ allocation, raw }} = b{k}; deallocate(allocation, raw); }}; ' for k in range(i))
        b+=f'let b{i} = match try_allocate_one<Node>() {{ None => {{ {back}return unit; }}, Some(bundle) => {{ bundle }}, }};\n'
    for i in range(N): b+=f'let Ow{i} {{ al{i}, rw{i} }} = own{i}(b{i}); let sl{i} = into_slot<Node>(rw{i});\n'
    b+='let life = lifetime_domain();\n'
    for i in range(N): b+=f'let n{i} = loan_read(life) {{ |s| initialize(sl{i}, Node {{ next: {O}::None, prev: {O}::None, key: u8({i}) }}, s) }};\n'
    fin=lambda i:f'let e{i} = loan_exclusive_read(life) {{ |g| destroy(n{i}, g) }}; deallocate(al{i}, erase_slot<Node>(e{i}));\n'
    gone=set()
    for j,o in enumerate(m):
        if o[0]=='free': b+=fin(o[1]); gone.add(o[1])
        else: b+=f"let z{j} = loan_read(life) {{ |s| {st(o,('pick0','pick1'),0)} unit }};\n"
    for i in range(N):
        if i not in gone: b+=fin(i)
    return out+'fn main() -> unit {\n'+b+'finalize_domain(life)\n}\n'
def main():
    C=sys.argv[1]; n=int(sys.argv[2]); seed=int(sys.argv[3]); native=len(sys.argv)>4
    D=tempfile.mkdtemp(dir='/tmp/s'); cnt=collections.Counter()
    def one(i):
        r=random.Random(i); g=gen(r); safe=all(run(g,p) for p in itertools.product((0,1),repeat=2))
        f=f'{D}/{i}.nl'; open(f,'w').write(text(g))
        x=subprocess.run([C,'--check',f],capture_output=True,text=True)
        code=(re.findall(r'\((\w+)\)\[(.*?)\]',x.stderr) or [('','ACCEPT' if x.returncode==0 else 'CRASH%d'%x.returncode)])[0]
        nat=''
        if x.returncode==0 and native:
            subprocess.run([C,'--emit-c17-to',f+'.c',f],check=True)
            subprocess.run(['gcc-14','-std=c17','-w','-O1','-fsanitize=address,undefined','-fno-sanitize-recover=all',f+'.c','-o',f+'.x'],check=True)
            nat='ok' if subprocess.run([f+'.x'],capture_output=True).returncode==0 else 'NATIVEBAD'
            os.remove(f+'.x'); os.remove(f+'.c')
        rep=sum(o[0]=='call' for o in g[1])>=6
        if x.returncode==0: 
            if safe: os.remove(f)
        if x.returncode==0 and not safe or nat=='NATIVEBAD' or 'CRASH' in code[1]: print('BAD',i,f,flush=True)
        return ('safe' if safe else 'unsafe','many' if rep else 'few',code[1],nat)
    for k in ThreadPoolExecutor(4).map(one,range(seed,seed+n)): cnt[k]+=1
    for k,v in sorted(cnt.items()): print(v,*k,sep='\t')
if __name__=='__main__': main()
