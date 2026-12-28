import ctypes,random,subprocess
from ctypes import *
def model(X,b,cap):
    i=0;d={};last=None;n=len(b);S=2
    def ap(k,t,m=1):
        if k in 'AP': d[t]=min(d.get(t,0)+m,2**32-1)
        elif k=='D': d.pop(t,None)
        elif k=='X' and t in d: d[t]=min(d[t]*2,2**32-1)
    while i<n:
        k=chr(b[i])
        if X=='C' and k=='B':
            if n-i<2:return 1,b''
            ap('A',b[i+1:i+2]);i+=2;continue
        if n-i<3:return 1,b''
        z=b[i+1]*256+b[i+2];i+=3;m=1
        if X=='A' and k=='P':
            if i>=n:return 1,b''
            m=b[i]+1;i+=1
        if z>n-i:return 1,b''
        t=b[i:i+z];i+=z
        if k in 'AD' or (X=='A' and k=='P') or (X=='D' and k=='X'): last=(k,t);ap(k,t,m)
        elif X=='B' and k=='R':
            if not last:return 1,b''
            ap(*last)
        else:return 1,b''
    if X=='H' and not d:return 4,b''
    o=b''
    for t,c in d.items():
        o+=len(t).to_bytes(2,'big')+c.to_bytes(4,'big')+(len(o).to_bytes(2,'big') if X=='G' else b'')+t
    return (2,b'') if len(o)>cap else (0,o)
K=dict(A='ADPP',B='ADRR',C='ADBB',D='ADXXX',E='AD',F='AD',G='AD',H='ADD')
random.seed(5)
for X in K:
    subprocess.check_call(['gcc','-O2','-shared','-fPIC',f'fixed/{X}/shelf.c','-o',f'tmp/l{X}.so'])
    f=CDLL(f'./tmp/l{X}.so').run;c={}
    for _ in range(60000):
        b=b''
        for j in range(random.randrange(16)):
            k=random.choice(K[X]) if random.random()<.99 else 'Z';z=random.choice([0,1,1,1,2]);t=bytes(random.choice(b'ab') for _ in range(z))
            if X=='C' and k=='B': b+=b'B'+random.choice([b'a',b'b']);continue
            b+=k.encode()+bytes([0,z])+(bytes([random.randrange(256)]) if k=='P' else b'')+t
        if random.random()<.1: b=b[:len(b)-random.randrange(4)] if len(b)>4 else b
        cap=random.choice([0,7,14,20,30,200]);o=create_string_buffer(300);o.raw=b'\xee'*300;u=c_size_t(9)
        a=[b,c_size_t(len(b)),o,c_size_t(cap),byref(u)]+([None] if X=='E' else [])
        r=f(*a);e,w=model(X,b,cap);c[r]=c.get(r,0)+1
        assert (r,o.raw[:u.value],u.value)==(e,w,len(w)),(X,b,cap,r,e)
        assert o.raw[cap:]==b'\xee'*(300-cap)
    print(X,'ok',c)
