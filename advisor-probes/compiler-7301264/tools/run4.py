import ctypes as C,random,subprocess,collections
R=random.Random(5);S=C.c_size_t
def lib(n): subprocess.run(['gcc-14','-std=gnu17','-w','-O1','-shared','-fPIC','-fsanitize=undefined','-fno-sanitize-recover=all',f'/tmp/w/new/{n}.c','-o',f'/tmp/w/new/{n}.so'],check=True);return C.CDLL(f'/tmp/w/new/{n}.so')
B=lambda b:((C.c_uint8*max(1,len(b)))(*b),S(len(b)))
h=lib('h');h.mode.restype=C.c_int64;c=lib('c');c.unique.restype=S;g=lib('g');g.hex.restype=C.c_int64;r=lib('r');r.answer.restype=C.c_int64
bad=[0]*4
for _ in range(3000):
    s=bytes(R.choices(range(4),k=R.randrange(12))) ; m=h.mode(*B(s)); bad[0]+= m!=(max(range(256),key=lambda x:(s.count(x),-x)))
    a=sorted(R.choices(range(6),k=R.randrange(10)));A=(C.c_uint32*max(1,len(a)))(*a);n=c.unique(A,S(len(a)));bad[1]+=list(A[:n])!=sorted(set(a))
    s=R.randbytes(R.randrange(30));o=(C.c_uint8*60)();n=g.hex(*B(s),o,S(60));bad[2]+=bytes(o[:max(n,0)]).decode()!=s.hex() or n<0
    x,y,z=[R.randbytes(R.randrange(6)) for _ in'abc'];p,q,t=[R.choice([0,9,10,200,4294967295]) for _ in'abc'];k=R.choice([400,20]);o=(C.c_uint8*400)();n=r.answer(o,S(k),*B(x),*B(y),*B(z),C.c_uint32(p),C.c_uint32(q),C.c_uint32(t))
    w=b'HTTP/1.1 %d\r\n%s: %d\r\n%s: %d\r\n%s: %d\r\n%s: %d\r\n\r\n%s'%(p,x,t,y,q,x,p,y,t,z);bad[3]+= (n!=-1) if len(w)>k else bytes(o[:max(n,0)])!=w
print('histogram compact growvec report wrong of 3000:',bad)
