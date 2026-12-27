import ctypes,random,sys
def lib(p):
    f=ctypes.CDLL(p).run; f.restype=ctypes.c_int32
    f.argtypes=[ctypes.c_char_p,ctypes.c_size_t,ctypes.c_char_p,ctypes.c_size_t,ctypes.POINTER(ctypes.c_size_t)]
    def g(b,cap):
        o=ctypes.create_string_buffer(cap+1);u=ctypes.c_size_t(9);r=f(b,len(b),o,cap,ctypes.byref(u));return r,o.raw[:u.value],u.value
    return g
Z,A,B=lib('./z.so'),lib('./a.so'),lib('./b.so')
def model(b,cap,w):
    d={};i=0
    while i<len(b):
        if len(b)-i<1+w: return 1,b'',0
        s=int.from_bytes(b[i+1:i+1+w],'big');k=b[i]
        if s>len(b)-i-1-w or k not in(65,68): return 1,b'',0
        t=b[i+1+w:i+1+w+s];i+=1+w+s
        if k==65:d[t]=d.get(t,0)+1
        else:d.pop(t,None)
    o=b''.join(len(t).to_bytes(w,'big')+c.to_bytes(4,'big')+t for t,c in d.items())
    return (2,b'',0) if len(o)>cap else (0,o,len(o))
def h(t):
    x=5381
    for c in t:x=x%(1<<24)*33+c
    return x
R=random.Random(7);n=0
for it in range(int(sys.argv[1])):
    w=R.choice((2,4));m=R.randint(1,60);mode=R.randrange(3)
    if mode<2: # all tags 2 bytes; mode 1: all in one or two chains
        slots=m*(3+w)//(1+w)+1; 
        al=[bytes((R.randrange(256),R.randrange(256))) for _ in range(1500)]
        if mode: s0=R.randrange(slots); al=[t for t in al if (h(t)%slots-s0)%slots<R.choice((1,1,2))]or al
        al=al[:R.randint(1,12)]
    else: al=[bytes(R.randrange(2) for _ in range(R.randrange(5))) for _ in range(10)]+[b'q'*R.choice((3,300,65535)) if it%50==0 else b'']
    b=b''.join(R.choice((b'A',b'A',b'D') )+len(t).to_bytes(w,'big')+t for t in (R.choice(al) for _ in range(m)))
    if R.random()<.1:b=b[:R.randrange(len(b)+1)]
    cap=R.choice((len(b)*3+50,)*4+(R.randrange(200),))
    e=model(b,cap,w)
    for f in ((Z,A) if w==2 else (B,)):
        n+=1
        if f(b,cap)!=e: print('DIFF',b,cap,e,f(b,cap));sys.exit(1)
# beta sizes around 2^16, 2^24
for s in (65535,65536,65537,0x1020304):
    t=bytes([7])*s; q=lambda k,t:k+len(t).to_bytes(4,'big')+t
    b=q(b'A',t)+q(b'A',b'')+q(b'A',t)+q(b'A',t[:-1]+b'x')+q(b'D',b'')
    for cap in (3*s+99,2*s+16,2*s+15): assert B(b,cap)==model(b,cap,4)
for x in (b'A\1\0\0\0',b'A\0\0\0',b'D\xff\xff\xff\xff',b'B\0\0\0\0'): assert B(x,9)==model(x,9,4)
print('ok',n)
