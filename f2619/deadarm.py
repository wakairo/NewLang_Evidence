"""PR 2619：関係を知ると来ない枝の中に「確かな誤り」がある形。関係を知らない検査が確かな誤りとして断り、開き直さないと、通る物を失う。
python3 deadarm.py 基準 候補 [種 本数]。基準が通して候補が断る物に !!!"""
import sys,subprocess,random,collections
from concurrent.futures import ProcessPoolExecutor
REL=[('half','x / usize(2)','{r} > x'),('min','if (x < y) { x } else { y }','{r} > x'),('min2','if (x < y) { x } else { y }','{r} > y'),('max','if (x < y) { y } else { x }','{r} < x'),
('sub','if (x < y) { usize(0) } else { x - y }','{r} > x'),('mod','if (y == usize(0)) { usize(0) } else { x % y }','{r} > x'),('same','x','{r} != x'),('loop','loop (i = usize(0)) { if (i < x) { continue(i + usize(1)); } else { break i; } }','{r} < x'),
('loop2','loop (i = usize(0)) { if (i < x) { if (i == y) { break i; } else { unit }; continue(i + usize(1)); } else { break i; } }','{r} > x'),('two','{ let a = x / usize(2); let b = a / usize(2); b }','{r} > x'),('call','g(x, y)','{r} > x')]
ERR=[('引き算','let z = usize(0) - usize(1);'),('足し算','let z = usize(18446744073709551615) + usize(1);'),('割り算','let z = usize(1) / usize(0);'),('assert','assert(false);'),('来ない範囲','let q = usize(3); let z = q - usize(4);'),
('要素','let w = Array<u8,2>{u8(1), u8(2)}; let z = loan_read(w) { |e| let s = array_span(e); read(element(s, usize(5))) };'),('u8','let z = u8(255) + u8(1);'),('値を使う','let z = {r} - {r}; let w = z - usize(1);')]
P='fn g(x: usize, y: usize) -> usize { if (y > x) { x } else { y } }\n'
def gen(r):
    n,b,c=r.choice(REL); e,x=r.choice(ERR); t=P+f'fn f(x: usize, y: usize) -> usize {{ {b} }}\n'
    d=r.choice([0,0,1]); f='f'
    if d: t+='fn f1(x: usize, y: usize) -> usize { let q = f(x, y); q }\n'; f='f1'
    rr='r'; cond=c.format(r='r'); bad=x.replace('{r}','r')
    shape=r.randrange(5)
    pre=f'let r = {f}(x, y);'
    if shape==0: b=f'{pre} if ({cond}) {{ {bad} unit }} else {{ unit }}; r'
    elif shape==1: b=f'{pre} if ({cond}) {{ {bad} return usize(1); }} else {{ unit }}; r'
    elif shape==2: b=f'{pre} let k = {cond}; if (k) {{ {bad} unit }} else {{ unit }}; r'
    elif shape==3: b=f'{pre} loop (j = usize(0)) {{ if (j < usize(3)) {{ if ({cond}) {{ {bad} unit }} else {{ unit }}; continue(j + usize(1)); }} else {{ break j; }} }}'
    else: b=f'{pre} let u = {f}(r, y); if ({cond}) {{ {bad} unit }} else {{ unit }}; u'
    extra=r.choice(['','let v = f(y, x); ','if (x > usize(100)) { let v = f(x, x); unit } else { unit }; '])
    t+=f'fn m(x: usize, y: usize) -> usize {{ {extra}{b} }}\n'
    t+='fn main() -> unit { let a = m(usize(7), usize(3)); let b = m(usize(2), usize(9)); unit }\n' if r.random()<.6 else 'export(c) fn go(x: usize, y: usize) -> usize { m(x, y) }\n'
    return (n,e,shape),t
def ck(K,t):
    q=subprocess.run([K,'--check','/dev/stdin'],input=t,capture_output=True,text=True); return q.returncode, q.stderr.split('\n')[0][11:140]
def one(s): k,t=gen(random.Random(s)); return s,k,t,ck(sys.argv[1],t),ck(sys.argv[2],t)
if __name__=='__main__':
    s,n=(int(sys.argv[3]),int(sys.argv[4])) if len(sys.argv)>4 else (1,1500); c=collections.Counter(); g=0
    with ProcessPoolExecutor(4) as ex:
        for s,k,t,a,b in ex.map(one,range(s,s+n),chunksize=10):
            c[('通す' if not a[0] else '断る')+'→'+('通す' if not b[0] else '断る')]+=1; c['診断が違う']+=bool(a[0] and b[0] and a!=b)
            if (a[0]==0)!=(b[0]==0) and g<6: g+=1; print('!!!',s,k,a,b); print(t)
    print(dict(c))
