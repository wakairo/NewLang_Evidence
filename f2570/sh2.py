# 左シフトの結果の範囲と、!= の範囲を狙う総当たり（PR 2566）。 a の範囲 × ずらす数の範囲 × 使い方。答えは interp.py
#   python3 sh2.py newlangc…
import sys,itertools,collections
from concurrent.futures import ProcessPoolExecutor
from interp import M
from rangerand import chk
def progs():
    for T,H in(('u8',255),('u16',65535)):
        for am,nm,n0,k in itertools.product((1,2,3,8,16,17,200),(1,2,4,8,9),(0,1,3),(-1,0,1)):
            if T=='u16' and am not in(3,17): continue
            top=max((x<<y)&H for x in range(am) for y in range(n0,n0+nm) if y<(8 if T=='u8' else 16)); mono=max(x<<y for x in range(am) for y in range(n0,n0+nm))
            for use in {f'r + {T}({min(H,max(0,H-top+k))})',f'{T}({min(H,max(0,top+k))}) - r'}:
                yield (T,am,nm,n0,k,use),f'fn f(x: {T}, z: usize) -> {T} {{ let a = x % {T}({am}); let m = z % usize({nm}); let n = m + usize({n0}); if (n < usize({8 if T=="u8" else 16})) {{ let r = a << n; let q = {use}; q }} else {{ x }} }}\n',T
    for T,H,B in(('u8',255,8),('u16',65535,16)):
        for lo,am,nm,n0,k in itertools.product((1,3,20,100,200),(1,2,20),(1,2,4),(0,1,3),(0,1)):
            low=min(((x+lo)<<y)&H for x in range(am) for y in range(n0,n0+nm)); 
            for sub in {low+k,(lo<<n0)&H,min(H,lo<<n0)}:
                if sub<=H: yield (T,lo,am,nm,n0,sub),f'fn f(x: {T}, z: usize) -> {T} {{ let a0 = x % {T}({am}); let a = a0 + {T}({lo}); let m = z % usize({nm}); let n = m + usize({n0}); let r = a << n; let q = r - {T}({sub}); q }}\n',T
    for T in('u8','i8','usize'):
        for m,o,k in itertools.product((1,2,5),('!=','=='),(0,1)):
            for use in(f'x + {T}(1)',f'x - {T}(1)',f'x - b',f'{T}(100) / x'):
                yield (T,m,o,use),f'fn f(x: {T}, z: usize) -> {T} {{ let b = {T}(u8(z % usize({m}))); if ({"x "+o+" b" if k else "b "+o+" x"}) {{ let r = {use}; r }} else {{ x }} }}\n',T
def one(x):
    n,t,T,K=x; m=M(t); bad=None
    X=range(256) if T=='u8' else range(-128,128) if T=='i8' else [*range(40),65534,65535] if T=='u16' else [*range(20),2**64-1]
    for v,z in itertools.product(X,range(0,72 if T=='u8' else 40)):
        r=m.run('f',[(v,T),(z,'usize')])
        if r[0]=='危険': bad=(v,z,r[1]); break
    return n,bad,[chk(k,t+'fn main() -> unit { unit }\n')[0] for k in K]
if __name__=='__main__':
    K=sys.argv[1:]; C=[collections.Counter() for _ in K]
    with ProcessPoolExecutor(4) as ex:
        for n,bad,r in ex.map(one,((*p,K) for p in progs()),chunksize=8):
            for i,x in enumerate(r):
                C[i]['危険' if bad else '安全','受理' if x=='OK' else x]+=1
                if x=='OK' and bad: print('!!!',K[i].split('/')[-1],n,bad)
    for k,c in zip(K,C): print(k,dict(c))
