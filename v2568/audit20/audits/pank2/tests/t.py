import ctypes,random,sys,subprocess,time
v=sys.argv[1]; src=sys.argv[2]; so=f'tmp/{v}{len(src)}.so'
subprocess.check_call(['clang','-O2','-w','-shared','-fPIC','-o',so,f'tmp/{src}/port.c'])
L=ctypes.CDLL('./'+so); L.run.argtypes=[ctypes.c_char_p,ctypes.c_size_t,ctypes.c_char_p,ctypes.c_size_t,ctypes.c_void_p]+([ctypes.c_void_p] if v=='E' else [])
M=2**32-1
def model(b,cap,lim):
    d={};i=0;last=None;n=len(b)
    if v=='E' and lim is not None: cap=min(cap,lim)
    while i<n:
        k=b[i:i+1]
        if v=='C' and k==b'B':
            if n-i<2:return 1,b''
            t=b[i+1:i+2];d[t]=d.get(t,0)+1;i+=2;continue
        ok=b'AD'+{'A':b'P','B':b'R','D':b'X'}.get(v,b'')
        if k not in ok or n-i<3:return 1,b''
        s=b[i+1]*256+b[i+2];i+=3;m=1
        if v=='A' and k==b'P':
            if i>=n:return 1,b''
            m=b[i]+1;i+=1
        if n-i<s:return 1,b''
        t=b[i:i+s];i+=s
        if k==b'R':
            if last is None:return 1,b''
            k,t=last
        else:last=(k,t)
        if k in b'AP':d[t]=min(M,d.get(t,0)+m)
        elif k==b'D':d.pop(t,None)
        elif t in d:d[t]=min(M,d[t]*2)
    if v=='H' and not d:return 4,b''
    o=b''
    for t,c in d.items():
        p=len(o)
        o+=len(t).to_bytes(2,'big')+c.to_bytes(4,'big')
        if v=='G':
            if len(o)+2+len(t)>cap or p>65535:return 2,b''
            o+=p.to_bytes(2,'big')
        o+=t
    return (2,b'') if len(o)>cap else (0,o)
def call(b,cap,lim=None):
    out=ctypes.create_string_buffer(b'\xee'*(cap+16),cap+16);u=ctypes.c_size_t(77)
    a=[b,len(b),out,cap,ctypes.addressof(u)]
    if v=='E':
        l=ctypes.c_size_t(lim or 0);a.append(ctypes.addressof(l) if lim is not None else None)
    r=L.run(*a);e=min(cap,lim) if lim is not None else cap
    assert out.raw[e:]==b'\xee'*(cap+16-e),'wrote past'
    return r,out.raw[:u.value]
if __name__=='__main__':
    R=random.Random(1);bad=0;codes={}
    kinds=b'AAAD'+{'A':b'PP','B':b'RRR','C':b'BBB','D':b'XX'}.get(v,b'')
    for j in range(60000):
        b=b''
        for _ in range(R.choice([0,1,2,5,12,80])):
            k=R.choice(kinds) if R.random()<.995 else R.randrange(256)
            if v=='C' and k==66:b+=bytes([66,R.choice(b'abc')]);continue
            t=bytes(R.choice(b'abc') for _ in range(R.choice([0,1,1,2])))
            b+=bytes([k,0,len(t)])+(bytes([R.choice([0,1,255])]) if v=='A' and k==80 else b'')+t
        if R.random()<.15:b=b[:R.randrange(len(b)+1)]
        full=model(b,10**9,None);cap=R.choice([200000,max(0,len(full[1])+R.randrange(-3,3)),R.randrange(30)])
        lim=R.choice([None,0,R.randrange(60),cap,cap+5,2**64-1]) if v=='E' else None
        x=model(b,cap,lim);y=call(b,cap,lim);codes[x[0]]=codes.get(x[0],0)+1
        if x!=y:
            bad+=1
            if bad<4:print('DIFF',b.hex(),cap,lim,x,y)
    print(v,src,'bad',bad,codes)
