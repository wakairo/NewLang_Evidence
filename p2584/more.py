import subprocess,re,sys,os,tempfile
H='/home/user/w/d18/'; NC=os.environ.get('NC',H+'b/newlangc'); PR=H+'probe'
DIAG=re.compile(rb'^(?:.*?):(\d+):(\d+)-(\d+):(\d+): error\((\w+)\)\[([\w-]+)\]: (.*)$')
SC=set('u8 u16 u32 u64 usize i8 i16 i32 i64 bool unit'.split())
class C:
    def __init__(s,b): s.b=b; s.at=list(range(len(b)))   # -1 = ours
    def edit(s,a,z,t): s.b=s.b[:a]+t+s.b[z:]; s.at=s.at[:a]+[-1]*len(t)+s.at[z:]
n=[0]
def check(b):
    n[0]+=1
    f=f'/tmp/more_{os.getpid()}.nl'; open(f,'wb').write(b)
    p=subprocess.run([NC,'--check',f],capture_output=True)
    if p.returncode==0: return None
    m=DIAG.match(p.stderr.split(b'\n')[0])
    if not m: return ('?',p.stderr.decode()[:200],0,0,'')
    L=[0]
    for i,c in enumerate(b):
        if c==10: L.append(i+1)
    g=[int(x) for x in m.groups()[:4]]
    return (m[6].decode(),m[5].decode(),L[g[0]-1]+g[1]-1,L[g[2]-1]+g[3]-1,m[7].decode())
def ask(b,a,z,code):
    p=subprocess.run([PR,str(a),str(z),code,'0'],input=b,capture_output=True)
    if p.returncode or p.stderr: raise SystemExit(f'PROBE {p.stderr.decode()[:1500]} {code} {a}')
    o=p.stdout
    if o.startswith(b'none'): return None
    h,o=o.split(b'\n',1); h=h.decode().split(); E=[]
    for _ in range(int(h[5])):
        l,o=o.split(b'\n',1); x,y,k=map(int,l.split()); E.append((x,y,o[:k])); o=o[k+1:]
    return dict(conf=int(h[0]),kind=h[1],rem=h[2]=='1',whole=(int(h[3]),int(h[4])),edits=E)
FN=re.compile(rb'\bfn\s+(\w+)\s*\(')
def func(b,pos):
    last=None
    for m in FN.finditer(b):
        if m.start()<=pos: last=m
        else: break
    if not last: return None
    # body
    i=last.end(); d=1
    while i<len(b) and d: d+= {40:1,41:-1}.get(b[i],0); i+=1
    j=b.find(b'{',i)
    if j<0: return None
    nx=re.compile(rb'^[ \t]*(unchecked|export|extern|fn|struct|sum)\b',re.M).search(b,j)
    e=nx.start() if nx else len(b)
    k=b.rfind(b'}',j,e)
    if k<0: k=e-1
    if pos>k+1 : return None
    return dict(name=last[1],sig=b[last.start():j],body=(j,k+1),params=b[last.end():i-1],res=b[i:j])
def mask(c,f,force=False):
    r=f['res'].split(b'->')[-1].strip().decode()
    ps=[p.split(b':')[-1].strip().decode() for p in f['params'].split(b',') if p.strip()]
    if not force and r in SC and all(p in SC for p in ps):
        t=b'{ masked_%s() }'%r.encode(); d=b'\nunchecked extern(c) fn masked_%s() -> %s;\n'%(r.encode(),r.encode())
        if d.strip() not in c.b: c.edit(len(c.b),len(c.b),d)
    else: t=b'{ loop (i = usize(0)) { continue(i); } }'
    c.edit(*f['body'],t)
def run(b,limit=5,cap=100):
    c=C(b); out=[]; r=check(b); st={}; seen=set(); first=True
    while r and cap:
        cap-=1
        code,cat,a,z,msg=r
        if code=='?' : out.append(dict(code='?',msg=cat,at=(0,0),line=0)); break
        pos=next((x for x in c.at[a:max(z,a+1)] if x>=0),-1); ours=a<len(c.at) and c.at[a]<0
        f=func(c.b,a); name=f and f['name']; s=st.setdefault(name,dict(n=0,guess=False,rem=False,masked=0,last=None))
        fix=None if ours else ask(c.b,a,z,code)
        key=(code,pos)
        if key in seen: fix=None
        show=first or (not ours and key not in seen and not(cat=='precision' and (s['guess'] or s['rem'])))
        seen.add(key)
        if show:
            s['n']+=1
            p=pos if pos>=0 else len(b)
            out.append(dict(code=code,cat=cat,msg=msg,at=p,line=b[:p].count(b'\n')+1,assumed=s['guess'] or s['rem'],
                fix=fix and dict(conf=fix['conf'],kind=fix['kind'],text=[(e[0],e[1],e[2].decode('utf8','replace')) for e in fix['edits']],
                new=apply(c.b,fix))))
        first=False
        if fix and s['n']<limit+1:
            for x,y,t in reversed(fix['edits']): c.edit(x,y,t)
            if fix['conf']==1: s['guess']=True
            if fix['rem']: s['rem']=True
        else:
            if not f or s['masked']>=2: break
            mask(c,f,s['masked']==1); s['masked']+=1
        r=check(c.b)
    return out,c.b
def apply(b,fix):
    w0,w1=fix['whole']; o=b''; at=w0
    for x,y,t in fix['edits']:
        if x<w0 or y>w1: continue
        o+=b[at:x]+t; at=y
    return (o+b[at:w1]).decode('utf8','replace')
if __name__=='__main__':
    for f in sys.argv[1:]:
        b=open(f,'rb').read(); o,cb=run(b)
        print('==',os.path.basename(f), b.decode() if len(b)<200 else '')
        for d in o:
            print('  ',d['line'],d['code'],'*' if d.get('assumed') else '',d['msg'][:60], ('-> %s/%d: %s'%(d['fix']['kind'],d['fix']['conf'],d['fix']['new'])) if d.get('fix') else '')
