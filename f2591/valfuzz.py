# 数を忘れて検査し直す決まり（#2567 の多段の呼出し、f1d51a8d）の乱数
#   python3 valfuzz.py 基準のnewlangc 調べるnewlangc 本数 [種]
# 値の引数（数、bool、構造体、配列、直和）と、ref の先の数を、層になった関数へ渡す。割り算、引き算、添字の前の確かめを、一部の種で外すか、別の値を確かめる。
# 調べる版は、いつも忘れる決まりを使う版か、上限を小さくした版。基準が断る物を受理したら !!!。両方が受理した物は、生成CをASan/UBSanで動かし、書いた値と結果を比べる
import sys,random,subprocess,tempfile,collections
from concurrent.futures import ProcessPoolExecutor
T='struct P { a: usize, b: bool }\nsum V { A(usize), B(bool), }\nstruct W { x: usize, y: usize, z: usize, h: HeapArray<u8> }\n'
SIG='s: span<write,u8>, d: ref<write,W>, e: ref<write,V>, n: usize, p: P, g: Array<usize,3>, v: V'
class G:
    def __init__(z,seed): z.r=random.Random(seed); z.k=100; z.w=z.r.choice([0,0,.05,.15]); z.e=z.r.random()<.1   # 直和の ref を渡すと使い回しが働かないので、1割だけ
    def nm(z,c='t'): z.k+=1; return f'{c}{z.k}'
    def num(z,U,d=0):
        r=z.r; q=r.random()
        if q<.45 or d>1: return r.choice(U)
        if q<.65: return f'usize({r.choice([0,1,2,3,4,7,9])})'
        if q<.8: return f'read(d@{r.choice(["x","y","z"])})'
        if q<.9: return 'len(s)'
        return 'p@a' if r.random()<.5 else f'loan_read(g) {{ |q| read(element(array_span(q), usize({r.randrange(3)}))) }}'
    def stm(z,U,lv,dep=0):
        r=z.r; q=r.random(); o=''
        def let(e):
            t=z.nm(); U.append(t); return f'let {t} = {e}; '
        a=z.num(U); b=z.num(U); A,B=z.nm('m'),z.nm('m'); o=f'let {A} = {a}; let {B} = {b}; '; bad=r.random()<z.w
        c=r.choice(U) if bad else B
        z0='usize(0)'
        if q<.16: return o+f'let {(t:=z.nm())} = if ({z0} < {c}) {{ {A} / {B} }} else {{ {z0} }}; '+(U.append(t) or '')
        if q<.26: return o+f'let {(t:=z.nm())} = if ({c} <= {A}) {{ {A} - {B} }} else {{ {z0} }}; '+(U.append(t) or '')
        if q<.38: return o+f'if ({c} < len(s)) {{ store(element(s, {B}), u8({r.randrange(9)})) }} else {{ unit }}; '
        if q<.44: return o+f'if ({c} < len(array_span(d@h))) {{ store(element(array_span(d@h), {B}), u8({r.randrange(9)})) }} else {{ unit }}; '
        if q<.60: return o+f'store(d@{r.choice(["x","y","z"])}, {A}); '
        if q<.64: return '' if not z.e else f'store(e, {r.choice(["V::B(true)","V::A("+r.choice(U)+")"])}); '
        if q<.70:
            t=z.nm(); U.append(t); return f'let {t} = match {r.choice(["v"]+["read(e)"]*z.e)} {{ A(k) => {{ k }}, B(b) => {{ usize(3) }}, }}; '
        if q<.76 and dep<2:
            U1,U2=list(U),list(U); return o+f'if ({A} < {B}) {{ {z.stm(U1,lv,dep+1)}unit }} else {{ {z.stm(U2,lv,dep+1)}unit }}; '
        if lv:
            t=z.nm(); e=z.call(U,r.randrange(lv)); U.append(t); return o+f'let {t} = {e}; '
        return o
    def val(z,U): return z.r.choice(['v',f'V::A({z.r.choice(U)})','V::B(false)'])
    def call(z,U,k):
        r=z.r; x=lambda: r.choice(U+['usize(0)','usize(1)','usize(3)','usize(5)'])
        return f'f{k}(s, d, e, {x()}, {r.choice(["p",f"P {{ a: {x()}, b: {r.choice(["true","false"])} }}"])}, {r.choice(["g",f"Array<usize,3>{{{x()}, {x()}, {x()}}}"])}, {z.val(U)})'
    def prog(z):
        o=z.prog1(); return o if z.e else o.replace('e: ref<write,V>, ','').replace('(s, d, e, ','(s, d, ')
    def prog1(z):
        r=z.r; o=T; L=r.choice([2,3,3,4])
        for i in range(L):
            U=['n']; b=''.join(z.stm(U,i) for _ in range(r.choice([1,2,2,3])))
            if i:
                for _ in range(r.choice([1,2,3])): t=z.nm(); e=z.call(U,i-1); U.append(t); b+=f'let {t} = {e}; '
                b+=z.stm(U,i)
            o+=f'fn f{i}({SIG}) -> usize {{ {b}{r.choice(U+['n','n','p@a'])} }}\n'
        z.k=100; U=['usize(2)','usize(3)','usize(0)']
        pre=f'store(d@x, usize({r.randrange(5)})); store(d@y, usize({r.randrange(5)})); '; b=''
        K=r.randrange(L)
        for _ in range(r.choice([2,2,3,4])):
            t=z.nm(); e=z.call(U,K if r.random()<.8 else r.randrange(L)).replace('(s, d, e, ','(s, d, e, ',1); U.append(t); b+=f'let {t} = {e}; '
            if r.random()<.6: b+=z.stm(U,0)
            for _ in range(r.choice([0,1,1,2])): # 確かめない使い方。呼んだ後の数を、まだ知っていると思って使う
                F=r.choice(['read(d@x)','read(d@y)','read(d@z)',t,t]+['match read(e) { A(k) => { k }, B(b) => { usize(0) }, }']*z.e); u=z.nm()
                b+=r.choice([f'let {u} = usize(9) / {F}; ',f'let {u}0 = {F}; store(element(array_span(d@h), {u}0), u8(5)); let {u} = usize(1); ',f'let {u} = usize(4) - {F}; ']); U.append(u)
                if r.random()<.3: b+=f'store(d@{r.choice("xyz")}, usize({r.randrange(5)})); '
        b+=f'let z1 = read(d@x); let z2 = read(d@y); if (usize(2) < len(o)) {{ store(element(o, usize(0)), {r.choice(U)}); store(element(o, usize(1)), z1); store(element(o, usize(2)), z2) }} else {{ unit }}'
        body='let p = P { a: usize(2), b: true }; let g = Array<usize,3>{usize(1), usize(0), usize(4)}; let v = V::A(usize(3)); '
        o+='export(c) fn go(nonnull s: span<write,u8>, nonnull o: span<write,usize>) -> unit { match try_heap_array<u8>(usize(5)) { None => { unit }, Some(h0) => { let w = W { x: usize(1), y: usize(2), z: usize(3), h: h0 }; let vv = V::A(usize(3)); loan_write(vv) { |e| loan_write(w) { |d| '+body+pre+b+' } }; let W { x, y, z, h } = w; release_heap(h); unit }, } }\n'
        return o
MAIN='#include "lib.h"\n#include <stdio.h>\n#include <string.h>\n#include <stdlib.h>\n'
def comp(k,f,d):
    q=subprocess.run([k,'--emit-c-library',d+'/lib',f],capture_output=True,text=True,timeout=120)
    return q.returncode,q.stderr
def one(a):
    B,K,seed=a; t=G(seed).prog()
    with tempfile.TemporaryDirectory() as d:
        f=d+'/a.nl'; open(f,'w').write(t); R=[]
        for i,k in enumerate((B,K)):
            import os; os.mkdir(f'{d}/{i}'); c,e=comp(k,f,f'{d}/{i}'); R.append((c,e[e.find('[')+1:e.find(']')] if c else '受理',e))
        (x,xe,xm),(y,ye,_)=R
        if x and not y: return seed,'!!! 基準が断り、調べる版が受理 '+xe
        if x: return seed,'両方断る'+(' '+xe if 'PARSE' in xe or 'TYPE' in xe or 'SYNTAX' in xe else '')
        if y: return seed,'基準だけ受理 '+ye
        O=[]
        for i in(0,1):
            open(f'{d}/{i}/m.c','w').write(MAIN+'int main(void) { for (size_t L = 0; L < 7; ++L) { uint8_t *b = calloc(L + 1, 1); size_t w[3] = {0}; go(b, L, w, 3); printf("%zu %zu %zu ", w[0], w[1], w[2]); for (size_t i = 0; i < L; ++i) printf("%d", b[i]); free(b); } }\n')
            q=subprocess.run(['gcc-14','-w','-std=c17','-O1','-fsanitize=address,undefined','-fno-sanitize-recover=all',f'{d}/{i}/m.c',f'{d}/{i}/lib.c','-o',f'{d}/{i}/x'],capture_output=True,text=True)
            if q.returncode: return seed,'!!! gcc '+q.stderr[:200]
            q=subprocess.run([f'{d}/{i}/x'],capture_output=True,text=True,timeout=20); O.append((q.returncode,q.stdout,q.stderr[:200]))
        if O[0]!=O[1] or O[0][0]: return seed,f'!!! 動作 {O}'
        return seed,'両方受理、動作が同じ'
if __name__=='__main__':
    if sys.argv[1]=='--show': print(G(int(sys.argv[2])).prog()); sys.exit()
    B,K,n=sys.argv[1],sys.argv[2],int(sys.argv[3]); s=int(sys.argv[4]) if len(sys.argv)>4 else 1; c=collections.Counter()
    with ProcessPoolExecutor(4) as p:
        for seed,r in p.map(one,[(B,K,i) for i in range(s,s+n)],chunksize=4):
            c[r[:60]]+=1
            if r[0]=='!' and c[r[:60]]<6: print(seed,r)
    for k,v in c.most_common(): print(v,k)
