# fz.py BIG NEW N SEED : programs like that of #2613 whose counters stay bounded, or not
# BIG prints the size of each inquiry and has no limit on it.
import sys,random,re,subprocess,os,json,resource
from multiprocessing import Pool
sys.path.insert(0,'/tmp/m/w35'); import gen
B,X,N,S=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
def make(seed):
    r=random.Random(seed); n=r.randint(2,4); o=[]
    src=gen.make(n,0); head=src[:src.index('export(c)')]
    if r.random()<.4:   # shorter words
        gen.W[:]=[w[:r.randint(1,3)] for w in ['red','blue','green','black','orange','cyan','magenta','white']]
        src=gen.make(n,0); head=src[:src.index('export(c)')]
        gen.W[:]=['red','blue','green','black','orange','cyan','magenta','white']
    cs=r.sample(['line','depth','seen'],r.randint(1,3)); first={c:r.choice([0,0,1]) for c in cs}
    low=[c for c in cs]
    carry=lambda f:', '.join(f(c) for c in cs)
    step={c:r.choice(['up','some','back']) for c in cs}
    body=[f'export(c) fn count(nonnull in: span<read,u8>) -> usize {{']
    body.append('    loop (from = usize(0), at = usize(0), '+carry(lambda c:f'{c} = usize({first[c]})')+') {')
    end=f'return {r.choice(cs)};'
    st=[f'        if (at >= len(in)) {{ {end} }} else {{ unit }};']
    st.append('        if (read(element(in, at)) != u8(10)) { continue(from, at + usize(1), '+carry(lambda c:c)+'); } else { unit };')
    if r.random()<.6: st.append(f'        if (at == from) {{ {end} }} else {{ unit }};')
    st.append(f'        let r = row(in, from, at, {cs[0]});')
    st.append(f'        if (!r@ok) {{ {end} }} else {{ unit }};')
    st.append('        let k = r@kind;')
    def cont(k):
        return 'continue(at + usize(1), at + usize(1), '+carry(lambda c: c+' + usize(1)' if step[c]=='up' or (step[c]=='some' and k==1) or (step[c]=='back' and k==1) else (c+' - usize(1)' if step[c]=='back' and k==2 else c))+');'
    ks=list(range(1,n+1)); r.shuffle(ks)
    for k in ks[:-1]:
        g=''.join(f' if ({c} == usize(0)) {{ {end} }} else {{ unit }};' for c in cs if step[c]=='back' and k==2)
        extra=''.join(f' if ({c} > at) {{ {end} }} else {{ unit }};' for c in cs if r.random()<.15)
        st.append(f'        if (k == u8({k})) {{{g}{extra} {cont(k)} }} else {{ unit }};')
    for i in range(r.randint(1,3)):
        v=r.choice(['at','from']); w=r.choice(['at','from'])
        t=r.choice([f'let a{i} = {v} < len(in); let z{i} = if (a{i}) {{ read(element(in, {v})) }} else {{ u8(0) }}; if (z{i} == u8(7)) {{ {end} }} else {{ unit }};',
          f'let a{i} = at >= len(in); let b{i} = {w} + usize(1) > len(in); if (a{i} && b{i}) {{ {end} }} else {{ unit }}; let z{i} = if (a{i}) {{ read(element(in, {w})) }} else {{ read(element(in, at)) }}; if (z{i} == u8(7)) {{ {end} }} else {{ unit }};',
          f'let q{i} = if ({v} <= len(in)) {{ len(in) - {v} }} else {{ usize(0) }}; if (q{i} > usize(0)) {{ if (read(element(in, {v})) == u8(9)) {{ {end} }} else {{ unit }}; }} else {{ unit }};'])
        st.insert(r.randint(max(3,len(st)-3),len(st)),'        '+t)
    k=9
    st.append('        '+cont(k))
    return head+'\n'.join(body+st)+'\n    }\n}\n'
def run(x,f):
    p=subprocess.run([x,'--check',f],stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,text=True,preexec_fn=lambda:resource.setrlimit(resource.RLIMIT_AS,(3<<30,3<<30)))
    e=p.stderr; m=re.search(r'error.*?\[(.*?)\]',e)
    return p.returncode,m and m[1],max([int(c) for c in re.findall(r'CELLS (\d+) \d+ 1',e)],default=0),re.search(r':(\d+:\d+)',e) and re.search(r':(\d+:\d+)',e)[1] if m else None
def one(i):
    f=f'/tmp/m/w35/z{S}-{i}.nl'; open(f,'w').write(make(S*100000+i)); a=run(B,f); b=run(X,f)
    if a[:2]==b[:2]: os.remove(f)
    return i,a,b
if __name__=='__main__':
    R=Pool(3).map(one,range(N),1)
    import collections
    print(collections.Counter((a[0],a[1],b[0],b[1]) for _,a,b in R))
    print('accepted, largest inquiry',sorted((a[2] for _,a,b in R if a[0]==0),reverse=True)[:12])
    print('refused, largest inquiry',sorted((a[2] for _,a,b in R if a[0]),reverse=True)[:12])
    print([ (i,a,b) for i,a,b in R if a[:2]!=b[:2]][:10])
