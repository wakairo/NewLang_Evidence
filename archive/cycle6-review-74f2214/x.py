"""random straight-line and IF programs over 3 allocated nodes: links, swaps of nodes / links / payloads, destroy+reinitialize, follow"""
import random,subprocess,sys,collections,os
from concurrent.futures import ThreadPoolExecutor
CC,N,S=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
O='Option<ptr<Node>>'
SH=[[('nx',O),('pv',O),('v','u8')],[('v','u8'),('nx',O),('pv',O)],[('nx',O),('v','u16'),('pv',O),('w','bool')],[('v','usize'),('nx',O),('pv',O)]]
def prog(seed):
    r=random.Random(seed); sh=r.choice(SH); ty=dict(sh)['v']; t=[0]
    def u(): t[0]+=1; return t[0]
    # node identity: (slot, generation). link value: None or that identity
    gen=[0,0,0]; mem=[{'nx':None,'pv':None,'v':10+i} for i in range(3)]; cur=['p0','p1','p2']; stale=False; exits=[]
    init=lambda v,n=None,p=None:'Node { '+', '.join(f"{f}: "+({'nx':n,'pv':p}[f] or O+'::None' if f in('nx','pv') else (f'{ty}({v})' if f=='v' else 'true')) for f,_ in sh)+' }'
    out=''; bad=False
    for _ in range(r.randint(4,14)):
        k=r.random(); i=r.randrange(3); j=r.randrange(3); f=r.choice(['nx','pv']); g=r.choice(['nx','pv']); n=u()
        W=lambda b:f"loan_read(d) {{ |s| let x = ref_from_ptr(write, {cur[i]}, s); let y = ref_from_ptr(write, {cur[j]}, s); {b} }};\n"
        if k<.35:
            if r.random()<.2: mem[i][f]=None; v=O+'::None'
            else: mem[i][f]=(j,gen[j]); v=f'{O}::Some({cur[j]})'
            out+=f"let o{n} = loan_read(d) {{ |s| let x = ref_from_ptr(write, {cur[i]}, s); replace(x@{f}, {v}) }};\n"
        elif k<.47:
            out+=W('swap(x, y)'); mem[i],mem[j]=mem[j],mem[i]
            if i==j: mem[i]=mem[i]
        elif k<.6: out+=W(f'swap(x@{f}, y@{g})'); mem[i][f],mem[j][g]=mem[j][g],mem[i][f]
        elif k<.65: out+=W('swap(x@v, y@v)'); mem[i]['v'],mem[j]['v']=mem[j]['v'],mem[i]['v']
        elif k<.75:
            v=20+n; q=f'q{n}'; gen[i]+=1; tk=r.random()<.5
            if tk: out+=f"let z{n} = loan_exclusive_read(d) {{ |z| let (old, empty) = take({cur[i]}, z); empty }};\nlet {q} = loan_read(d) {{ |s| initialize(z{n}, {init(v)}, s) }};\n"
            else: out+=f"let z{n} = loan_exclusive_read(d) {{ |z| destroy({cur[i]}, z) }};\nlet {q} = loan_read(d) {{ |s| initialize(z{n}, {init(v)}, s) }};\n"
            cur[i]=q; mem[i]={'nx':None,'pv':None,'v':v}
        else:
            st=[(a,b) for a in range(3) for b in('nx','pv') if mem[a][b] and gen[mem[a][b][0]]!=mem[a][b][1]]
            if st and r.random()<.7: i,f=r.choice(st)
            l=mem[i][f]; out+=f"let l{n} = loan_read(d) {{ |s| let x = ref_from_ptr(read, {cur[i]}, s); read(x@{f}) }};\n"
            if l and gen[l[0]]!=l[1]:
                if r.random()<.4: continue      # only copied
                bad=True; out+=f"let m{n} = match l{n} {{ None => {{ {ty}(0) }}, Some(q) => {{ loan_read(d) {{ |s| let x = ref_from_ptr(read, q, s); read(x@v) }} }}, }};\n"; break
            out+=f"let m{n} = match l{n} {{ None => {{ {ty}(0) }}, Some(q) => {{ loan_read(d) {{ |s| let x = ref_from_ptr(read, q, s); read(x@v) }} }}, }};\nassert(m{n} == {ty}({mem[l[0]]['v'] if l else 0}));\n"
    end=''.join(f"let e{i} = loan_exclusive_read(d) {{ |z| destroy({cur[i]}, z) }}; let r{i} = erase_slot<Node>(e{i}); deallocate(a{i}, r{i});\n" for i in r.sample(range(3),3))
    body=out+end+'finalize_domain(d);\nunit'
    for i in (2,1,0):
        back=''.join(f"let e{j} = loan_exclusive_read(d) {{ |z| destroy(p{j}, z) }}; let r{j} = erase_slot<Node>(e{j}); deallocate(a{j}, r{j});\n" for j in range(i))+('finalize_domain(d); ' if i else '')
        body=f"match try_allocate_one<Node>() {{ None => {{ {back}unit }}, Some(g{i}) => {{\n"+('let d = lifetime_domain();\n' if i==0 else '')+f"let OneBacking {{ allocation, raw }} = g{i}; let a{i} = allocation; let s{i} = into_slot<Node>(raw);\nlet p{i} = loan_read(d) {{ |s| initialize(s{i}, {init(10+i)}, s) }};\n"+body+" }, }"
    return 'struct Node { '+', '.join(f'{a}: {b}' for a,b in sh)+' }\nfn main() -> unit {\n'+body+'\n}\n',bad
def one(seed):
    s,bad=prog(seed); p=f'/tmp/x/w/{seed}'; open(p+'.nl','w').write(s)
    c=subprocess.run([CC,p+'.nl'],capture_output=True,text=True)
    if c.returncode: 
        import re; code=(re.findall(r'\[([A-Z0-9-]+)\]',c.stderr) or ['CRASH '+c.stderr[-300:]])[0]; return seed,bad,code
    if bad: return seed,bad,'FALSE ACCEPT'
    open(p+'.c','w').write(c.stdout); o=r=0
    b=subprocess.run(['gcc-14','-std=c17','-Wall','-Wextra','-Werror','-pedantic-errors','-O'+'02'[seed%2]]+(['-fsanitize=address,undefined'] if seed%2 else [])+[p+'.c','-o',p],capture_output=True,text=True)
    if b.returncode: return seed,bad,'CC '+b.stderr[:300]
    x=subprocess.run([p],capture_output=True,text=True); os.remove(p)
    return seed,bad,'ok' if x.returncode==0 else f'RUN {x.returncode} {x.stderr[:200]}'
os.makedirs('/tmp/x/w',exist_ok=True)
with ThreadPoolExecutor(4) as e: R=list(e.map(one,range(S,S+N)))
C=collections.Counter((b,c) for _,b,c in R)
for k,v in C.most_common(): print(v,k,[s for s,b,c in R if (b,c)==k][:4])
