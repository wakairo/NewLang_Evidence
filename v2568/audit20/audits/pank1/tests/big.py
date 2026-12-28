import sys; sys.path.insert(0,'tmp')
from fuzz import *
def c(k,t): return k+len(t).to_bytes(2,'big')+t
def go(p,d,cap,lim=None,name=''):
    L=load(p); x=p[-1]
    def f():
        t=time.time(); g=call(L,x,d,cap,lim); t=time.time()-t
        return ('ok' if g==model(x,d,cap,lim) else 'DIFF')+f' code={g[0]} {t:.2f}s'
    print(name,p,child(f),flush=True)
for p in ('A','fixed/A'):
    go(p,b'BaBbBc',100,None,'3B'); go(p,b'BaBbBcBd',100,None,'4B'); go(p,b''.join(b'B'+bytes([i%256]) for i in range(100000)),10**5,None,'100k B')
def model_fast(*a): return None
big=b'x'*65535
for p in ('B','fixed/B'):
    go(p,c(b'R',b''),100,None,'R first'); 
    d=c(b'A',big)+c(b'R',b'')*20000
    go(p,d,70000,None,'A65535+20000R')
    go(p,c(b'D',big)+c(b'R',b'')*20000,70000,None,'D65535+20000R')
go('B',c(b'A',big),70000,None,'A65535 alone')
for p in ('C','fixed/C'): go(p,c(b'A',b'a'),100,None,'limit NULL'); go(p,c(b'A',b'a'),100,5,'limit 5')
def alias(p):
    L=load(p)
    def f():
        d=c(b'A',b'a'); O=C.create_string_buffer(100); u=Z(50); r=L.run(d,Z(4),O,Z(100),C.byref(u),C.byref(u)); return r,u.value
    print('limit==used',p,child(f))
alias('C'); alias('fixed/C')
for k in (65527,65528,65529):  # first record is 8+a bytes, then two more
    d=c(b'A',b'y'*(k-8+0))+c(b'A',b'q')+c(b'A',b'')
    go('E',d,200000,None,f'E second place {k}')
d=c(b'A',b'y'*65527)+c(b'A',b'q'); go('E',d,200000,None,'E second place 65535')
d=c(b'A',b'y'*65528)+c(b'A',b'q'); go('E',d,200000,None,'E second place 65536')
many=b''.join(c(b'A',b'%d'%i) for i in range(100000))
go('D',many.replace(b'A',b'D'),10,None,'D 100k'); go('E',many,10**7,None,'E 100k')
go('F',(b'P\0\1\xffa')*100000,100,None,'F 100k x256')
for k in (30,31,32,33): go('G',c(b'A',b'a')+c(b'X',b'a')*k+c(b'A',b'a'),100,None,f'G {k} X')
go('F',b'P\0\0',9,None,'P cut'); go('F',b'P\xff\xff\0'+big,70000,None,'P max')
