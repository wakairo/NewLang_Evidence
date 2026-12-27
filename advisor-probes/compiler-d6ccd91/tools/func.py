import ctypes as C,random,subprocess,sys,base64,itertools
D=sys.argv[1]; R=random.Random(7); L={}
def lib(n):
    subprocess.run(['gcc-14','-std=gnu17','-w','-O1','-shared','-fPIC','-fsanitize=undefined','-fno-sanitize-recover=all',f'{D}/{n}.c','-o',f'{D}/{n}.so'],check=True); return C.CDLL(f'{D}/{n}.so')
S=C.c_size_t
def B(b): return (C.c_uint8*max(1,len(b)))(*b),S(len(b))
def rb(n,al): return bytes(R.choice(al) for _ in range(R.randrange(n)))
def rep(n,f,k=1500):
    bad=sum(not f() for _ in range(k)); print(n,'wrong',bad,'of',k)
b=lib('base64'); b.b64.restype=C.c_int64
def t():
    s=rb(40,range(256)); o=(C.c_uint8*80)(); n=b.b64(*B(s),o,S(80)); return n>=0 and bytes(o[:n])==base64.b64encode(s)
rep('base64',t)
g=lib('bigadd'); g.big_add.restype=C.c_int64; g.big_mul.restype=C.c_bool
I=lambda d:sum(x*10**i for i,x in enumerate(d))
def t():
    x,y=rb(12,range(10)),rb(12,range(10)); o=(C.c_uint8*30)(); n=g.big_add(*B(x),*B(y),o,S(30)); p=(C.c_uint8*30)()
    return n>=0 and I(o[:n])==I(x)+I(y) and g.big_mul(*B(x),*B(y),p,S(30)) and I(p)==I(x)*I(y)
rep('bigadd',t)
e=lib('edit'); e.edit_distance.restype=C.c_int64
def lev(a,b):
    r=list(range(len(b)+1))
    for i,c in enumerate(a):
        q=[i+1]
        for j,d in enumerate(b): q.append(min(r[j+1]+1,q[j]+1,r[j]+(c!=d)))
        r=q
    return r[-1]
def t(): x,y=rb(12,b'abc'),rb(12,b'abc'); return e.edit_distance(*B(x),*B(y))==lev(x,y)
rep('edit',t)
n_=lib('ini'); n_.ini_get.restype=C.c_int64
def t():
    ls=[R.choice([b'a = 1',b' b=xy ',b';a=9',b'',b'junk',b'a=  zz',b'b =']) for _ in range(R.randrange(6))]; s=b'\n'.join(ls); k=R.choice([b'a',b'b',b'c']); w=None
    for l in ls:
        if l[:1]!=b';' and b'=' in l:
            q,v=l.split(b'=',1)
            if q.strip(b' ')==k: w=v.strip(b' ')
    o=(C.c_uint8*50)(); r=n_.ini_get(*B(s),*B(k),o,S(50)); return r==-1 if w is None else (r==len(w) and bytes(o[:r])==w)
rep('ini',t)
q=lib('queue'); q.delay.restype=C.c_int64
def t():
    s=rb(40,range(256)); z=R.randrange(1,8); o=(C.c_uint8*60)(); r=q.delay(*B(s),o,S(60),S(z)); m=max(0,len(s)-z); return r==m and bytes(o[:m])==s[:m]
rep('queue',t)
l=lib('rle'); l.rle_encode.restype=l.rle_decode.restype=C.c_bool
def t():
    s=b''.join(bytes([R.randrange(3)])*R.choice([1,2,3,300]) for _ in range(R.randrange(5))); o=(C.c_uint8*99)(); u=S(); ok=l.rle_encode(*B(s),o,S(99),C.byref(u)); c=bytes(o[:u.value])
    d=(C.c_uint8*2000)(); v=S(); ok2=l.rle_decode(*B(c),d,S(2000),C.byref(v)); return ok and ok2 and bytes(d[:v.value])==s and all(c[::2])
rep('rle',t,400)
s_=lib('sort'); s_.lower.restype=S; s_.smallest.restype=C.c_int64
def t():
    x=[R.randrange(20) for _ in range(R.randrange(15))]; a=(C.c_uint32*max(1,len(x)))(*x); m=s_.smallest(a,S(len(x))); s_.sort_keys(a,S(len(x))); y=sorted(x); k=R.randrange(21)
    return m==(x.index(min(x)) if x else -1) and list(a[:len(x)])==y and s_.lower(a,S(len(x)),C.c_uint32(k))==sum(v<k for v in y)
rep('sort',t)
p=lib('topo'); p.topo.restype=C.c_bool
def t():
    n=R.randrange(1,7); E=[(R.randrange(n),R.randrange(n)) for _ in range(R.randrange(7))]; r=sum(E,()); a=(C.c_uint32*max(1,len(r)))(*r); o=(C.c_uint32*n)(); ok=p.topo(a,S(len(r)),o,S(n))
    ex=any(all(z.index(t_)>z.index(d) for t_,d in E) for z in itertools.permutations(range(n))) if n<6 else ok
    return ok==ex and (not ok or (sorted(o)==list(range(n)) and all(list(o).index(t_)>list(o).index(d) for t_,d in E)))
rep('topo',t,500)
f=lib('utf8'); f.utf8_count.restype=C.c_int64
def t():
    s=''.join(R.choice(['a','é','あ','😀']) for _ in range(R.randrange(6))).encode()
    if R.random()<.5 and s: s=bytearray(s); s[R.randrange(len(s))]=R.choice([0x80,0xc0,0xe0,0xed,0xa0,0xf4,0x90,0xff,0x41]); s=bytes(s)
    try:w=len(s.decode())
    except UnicodeDecodeError:w=-1
    return f.utf8_count(*B(s))==w
rep('utf8',t,4000)
v=lib('varint'); v.put_varint.restype=S; v.sum_varints.restype=C.c_int32
def t():
    X=[R.choice([0,1,127,128,300,2**62,2**63,2**64-1]) for _ in range(R.randrange(4))]; bs=b''
    for x in X: o=(C.c_uint8*12)(); k=v.put_varint(o,S(12),C.c_uint64(x)); bs+=bytes(o[:k])
    T=C.c_uint64(); r=v.sum_varints(*B(bs),C.byref(T)); return (r==0 and T.value==sum(X)) if sum(X)<2**64 else r==4
rep('varint',t)
w=lib('words'); w.top_count.restype=C.c_int64
def t():
    ws=[R.choice([b'a',b'bb',b'Cat',b'dog']) for _ in range(R.randrange(12))]; r=w.top_count(*B(b' .'.join(ws)),S(4+R.randrange(4))); return r==(max(map(ws.count,ws)) if ws else 0)
rep('words',t)
