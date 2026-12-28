import ctypes as C,random,sys,os,time
Z=C.c_size_t
def model(x,d,cap,lim=None):
    if x=='C' and lim is not None: cap=min(cap,lim)
    sh={};i=0;last=None;n=len(d)
    def add(t,m=1): sh[t]=min(sh.get(t,0)+m,2**32-1)
    while i<n:
        k=d[i:i+1]
        if x=='A' and k==b'B':
            if n-i<2: return 1,b''
            add(d[i+1:i+2]); i+=2; continue
        if n-i<3: return 1,b''
        s=d[i+1]*256+d[i+2]; h=3; m=1
        if x=='F' and k==b'P':
            if n-i<4: return 1,b''
            m=d[i+3]+1; h=4; k=b'A'
        if n-i-h<s: return 1,b''
        t=d[i+h:i+h+s]; i+=h+s
        if x=='B':
            if k==b'R':
                if last is None: return 1,b''
                k,t=last
            else: last=(k,t)
        if k==b'A': add(t,m)
        elif k==b'D': sh.pop(t,None)
        elif x=='G' and k==b'X':
            if t in sh: sh[t]=min(sh[t]*2,2**32-1)
        else: return 1,b''
    if x=='D' and not sh: return 4,b''
    o=b''
    for t,c in sh.items():
        p=len(o)
        if x=='E':
            if p>65535: return 2,b''
        o+=len(t).to_bytes(2,'big')+c.to_bytes(4,'big')+(p.to_bytes(2,'big') if x=='E' else b'')+t
        if len(o)>cap: return 2,b''
    return 0,o
def load(p):
    so=f'tmp/{p}/w.so'
    if os.system(f'clang -std=c17 -w -O1 -shared -fPIC -Itmp/{p} -o {so} tmp/w.c'): raise SystemExit
    return C.CDLL(os.path.abspath(so))
def call(L,x,d,cap,lim=None,fail=0):
    I=C.create_string_buffer(d,len(d)+1); O=C.create_string_buffer(b'\xa5'*(cap+16),cap+16); u=Z(77)
    C.c_long.in_dll(L,'nth').value=0; C.c_long.in_dll(L,'failat').value=fail
    a=[I,Z(len(d)),O,Z(cap),C.byref(u)]
    if x=='C': a.append(None if lim is None else C.byref(Z(lim)))
    r=L.run(*a)
    assert C.c_long.in_dll(L,'live').value==0,'leak'
    eff=cap if lim is None else min(cap,lim)
    assert O.raw[eff:]==b'\xa5'*(cap+16-eff),'over'
    return r,O.raw[:u.value] if r==0 else (b'' if u.value==0 else b'BADUSED')
def gen(x,R):
    ks={'A':b'ADB','B':b'ADR','F':b'ADP','G':b'ADX'}.get(x,b'AD'); w=R.choice([1,4])
    al=R.choice([b'a',b'ab',bytes(range(256))]); o=b''
    for _ in range(R.choice([0,1,3,8,30,80])):
        k=R.choice(ks+b'A'*w) if R.random()>.004 else R.randrange(256)
        t=bytes(R.choice(al) for _ in range(R.choice([0,1,1,2,3])))
        o+=bytes([k])
        if x=='A' and k==66: o+=bytes([R.choice(al)]); continue
        o+=len(t).to_bytes(2,'big')
        if x=='F' and k==80: o+=bytes([R.randrange(256)])
        o+=t
    if x=='A' and R.random()<.3: o=b''.join(b'B'+bytes([R.randrange(256)]) for _ in range(R.randrange(12)))
    if R.random()<.1 and o: o=o[:R.randrange(len(o))]
    return o
def child(f):
    r,w=os.pipe(); p=os.fork()
    if p==0:
        os.dup2(os.open('/dev/null',1),2)
        try: m=str(f())
        except Exception as e: m='EXC '+repr(e)[:300]
        os.write(w,m.encode()); os._exit(0)
    os.close(w); m=os.read(r,9999).decode(); os.close(r); st=os.waitpid(p,0)[1]
    return m if st==0 else f'SIGNAL {st&127}'
if __name__=='__main__':
  for p in sys.argv[1:]:
    x=p[-1]; L=load(p); stats={}; bad=None; t0=time.time()
    for batch in range(150):
        def many():
            c={}
            for j in range(200):
                R=random.Random(batch*1000+j); d=gen(x,R); full=len(model(x,d,10**9)[1])
                cap=max(0,R.choice([full,full-1,full+5,R.randrange(full+1)]))
                lim=R.choice([None,0,full,full-1 if full else 0,2**64-1]) if x=='C' else None
                e=model(x,d,cap,lim); g=call(L,x,d,cap,lim); 
                if e!=g: return f'DIFF {d[:80]!r} cap={cap} lim={lim} want={e} got={g}'
                c[e[0]]=c.get(e[0],0)+1
                fa=R.choice([1,2])
                if j%10==0 and call(L,x,d,cap,lim,fa)!=(3,b''): return 'fail-alloc'
            return repr(c)
        m=child(many)
        if m.startswith('{'):
            for k,v in eval(m).items(): stats[k]=stats.get(k,0)+v
        else: bad=bad or m
    print(p,'answers',stats,'first bad:',bad,flush=True)
