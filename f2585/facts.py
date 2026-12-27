"""答えの使い回し（#2567、2版目）：同じ引数で2回呼び、間で呼ぶ側の知っている事実だけが変わる組。戻り値（と書いた値）を、2回とも割り算、引き算、添字に使う。
python3 facts.py 切った版 使う版…"""
import subprocess,sys,itertools,collections,os
from concurrent.futures import ThreadPoolExecutor
from pairs import run
D='struct R { a: usize, b: usize }\nsum K { One(usize), Two, }\n'
B={ # 本体（a, b: usize）。戻り値は usize
'比べて1か0':'if (a < b) { usize(1) } else { usize(0) }','差か0':'if (a < b) { b - a } else { usize(0) }','小さい方':'if (a < b) { a } else { b }','そのまま':'a','足す1':'if (a < usize(100)) { a + usize(1) } else { usize(0) }',
'余り':'if (b == usize(0)) { usize(0) } else { a % b }','商':'if (b == usize(0)) { usize(0) } else { a / b }','0なら1':'if (a == usize(0)) { usize(1) } else { a }','早く返す':'if (b <= a) { return usize(0); } else { unit }; let d = b - a; d',
'くり返し':'loop (i = usize(0)) { if (i < a) { continue(i + usize(1)); } else { break i; } }','くり返しの途中':'loop (i = usize(0)) { if (i < a) { if (i == b) { break i; } else { continue(i + usize(1)); } } else { break usize(0); } }',
'2段の比べ':'if (a < b) { if (b <= a) { usize(0) } else { usize(2) } } else { usize(0) }','否か':'if (a == b) { usize(0) } else { usize(1) }'}
G={'a<b':'a < b','b<=a':'b <= a','0<a':'usize(0) < a','a<9':'a < usize(9)','a==b':'a == b','a!=b':'a != b','0<b':'usize(0) < b','a==5':'a == usize(5)'}
U={'割る':'let u{i} = usize(9) / r{i}; ','1引く':'let u{i} = r{i} - usize(1); ','aから引く':'let u{i} = a - r{i}; ','bから引く':'let u{i} = b - r{i}; ','8から引く':'let u{i} = usize(8) - r{i}; ','0なら割る':'if (r{i} == usize(0)) { let z{i} = usize(1) / usize(0); unit } else { unit }; '}
FORM={'値':('g(a, b)',''),'refへ書く':('{ let q = usize(7); let k = loan_write(q) { |w| p(w, a, b) }; q }','fn p(w: ref<write,usize>, a: usize, b: usize) -> unit { let k = g(a, b); store(w, k) }\n'),'struct':('{ let q = s(a, b); q@a }','fn s(a: usize, b: usize) -> R { let k = g(a, b); R { a: k, b: a } }\n'),'直和':('{ let q = t(a, b); match q { One(v) => { v }, Two => { usize(1) }, } }','fn t(a: usize, b: usize) -> K { let k = g(a, b); if (k == usize(0)) { K::Two } else { K::One(k) } }\n'),'2段':('h(a, b)','fn h(a: usize, b: usize) -> usize { let k = g(a, b); k }\n')}
def text(b,g,u,f,o,e):
    c,ex=FORM[f]; one=lambda i:f'let r{i} = {c}; '+U[u].replace('{i}',str(i))
    A=f'if ({G[g]}) {{ {one(0)}unit }} else {{ unit }}; '; Z=one(1)
    body={'守って、素で':A+Z,'素で、守って':'let r1 = '+c+'; '+A+U[u].replace('{i}',str(1)),'守るだけ':A,'裏の腕':f'if ({G[g]}) {{ {one(0)}unit }} else {{ {one(1)}unit }}; ','素で呼び、守って使う':f'let q0 = {c}; '+A}[o]
    m='export(c) fn go(a: usize, b: usize) -> usize { let r = f(a, b); r }\n' if e else ''
    return D+f'fn g(a: usize, b: usize) -> usize {{ {B[b]} }}\n{ex}fn f(a: usize, b: usize) -> usize {{ {body}usize(0) }}\n{m}fn main() -> unit {{ unit }}\n'
if __name__=='__main__':
    X=sys.argv[1:]; c=collections.Counter(); J=list(itertools.product(B,G,U,FORM,('守って、素で','素で、守って','守るだけ','裏の腕','素で呼び、守って使う'),(0,1))); s=int(os.environ.get('STEP','7')); J=J[int(os.environ.get('FROM','0'))::s]
    def one(j): t=text(*j); return j,[run(x,t) for x in X]
    with ThreadPoolExecutor(4) as ex:
        for j,r in ex.map(one,J):
            c['受理' if r[0][0]==0 else '断る '+r[0][1]]+=1
            for x,y in zip(X[1:],r[1:]):
                if y!=r[0]:
                    w=('受理に変わる ' if y[0]==0 else '断るに変わる ' if r[0][0]==0 else '診断だけ違う ')+x; c[w]+=1
                    if c[w]<4: print(w,j,r[0],y)
    print(len(J),dict(c))
