# 多段の呼出し（#2567 の3本目）。候補を見る前（2026-12-28 JST）に固定した
#   python3 deepcall.py newlangc       合格の形（0開始と未知の開始）と、深い所の1回だけが違う悪い形。生成Cの書いた位置と中身も見る
# 見る点: (1) 良を受理して、書いた中身が正しい (2) 本体を開くのをやめた呼出しの効果を、呼ぶ側の事実から必ず消す (3) 順番や無関係な関数で合否が変わらない
import subprocess,sys,tempfile,time,itertools
PUT={'assert':'fn f0(s: span<write,u8>, at: usize) -> usize { assert(at < len(s)); store(element(s, at), u8(1)); at + usize(1) }\n','if':'fn f0(s: span<write,u8>, at: usize) -> usize { if (at < len(s)) { store(element(s, at), u8(1)); at + usize(1) } else { at } }\n'}
def up(n,w=3,args='s: span<write,u8>, at: usize',pre='s, ',ret='usize'):
    o=''
    for i in range(1,n+1): o+=f'fn f{i}({args}) -> usize {{ '+' '.join(f'let a{j} = f{i-1}({pre}{"at" if j==0 else f"a{j-1}"});' for j in range(w-1))+f' f{i-1}({pre}a{w-2}) }}\n'
    return o
def line(n): return ''.join(f'fn f{i}(s: span<write,u8>, at: usize) -> usize {{ f{i-1}(s, at) }}\n' for i in range(1,n+1))
def comp(k,t,main,d,lib=True):
    open(d+'/a.nl','w').write(t); t0=time.time(); q=subprocess.run([k,'--emit-c-library',d+'/lib',d+'/a.nl'],capture_output=True,text=True); s=time.time()-t0
    if q.returncode: return q.stderr[q.stderr.find('[')+1:q.stderr.find(']')],s
    if main:
        open(d+'/m.c','w').write('#include "lib.h"\n#include <stdlib.h>\n#include <stdio.h>\n#include <string.h>\n'+main)
        q=subprocess.run(['gcc-14','-w','-std=c17','-O1','-fsanitize=address,undefined','-fno-sanitize-recover=all',d+'/m.c',d+'/lib.c','-o',d+'/x'],capture_output=True,text=True)
        if q.returncode: return 'gccが断る '+q.stderr[:200],s
        q=subprocess.run([d+'/x'],capture_output=True,text=True)
        if q.returncode: return f'動作が違う {q.returncode} {(q.stdout+q.stderr)[:150]}',s
    return '受理',s
def main1(n,start,end):   # n個だけ、start から書く。前後は変わらない
    return f'int main(void) {{ size_t L = {start+n+3}; uint8_t *p = calloc(L, 1); size_t r = go(p, L, {start}); for (size_t i = 0; i < L; ++i) if (p[i] != (i >= {start} && i < {start+n})) {{ printf("at %zu\\n", i); return 1; }} free(p); return r != {end}; }}\n'
GO=lambda n,a:f'export(c) fn go(nonnull s: span<write,u8>, at: usize) -> usize {{ f{n}(s, {a}) }}\n'
OTHER=''.join(f'fn z{i}(n: usize) -> usize {{ n }}\n' for i in range(30))
# 深い所の1回だけが悪い。葉は at を数え、at が「当たり」の時だけ効果を起こす
AR='s: span<write,u8>, d: ref<write,W>, at: usize'; W='struct W { v: usize, h: HeapArray<u8> }\n'
def deep(n,leaf,use,hit,start='usize(0)'):
    mk='export(c) fn go(nonnull s: span<write,u8>, n: usize) -> usize { match try_heap_array<u8>(usize(9)) { None => { usize(0) }, Some(q) => { let w = W { v: usize(3), h: q }; let r = loan_write(w) { |d| '+use.replace('CALL',f'f{n}(s, d, {start})')+' }; let W { v, h } = w; release_heap(h); r }, } }\n'
    return W+f'fn f0({AR}) -> usize {{ if (at == usize({hit})) {{ {leaf} }} else {{ unit }}; if (at < usize(1000000)) {{ at + usize(1) }} else {{ at }} }}\n'+up(n,3,AR,'s, d, ')+mk
NOP='unit'; Z0='store(d@v, usize(0)); unit'; S0='if (usize(0) < len(s)) { store(element(s, usize(0)), u8(0)); } else { unit }; unit'; H0='match try_heap_array<u8>(usize(1)) { None => { unit }, Some(x) => { release_heap(replace(d@h, x)); unit }, }'
USE={'除数':(Z0,'store(d@v, usize(3)); let c = CALL; usize(9) / read(d@v)'),'要素の除数':(S0,'if (usize(0) < len(s)) { store(element(s, usize(0)), u8(3)); let c = CALL; usize(u8(9) / read(element(s, usize(0)))) } else { usize(0) }'),
 '長さ':(H0,'let c = CALL; usize(read(element(array_span(d@h), usize(5))))'),'借りた範囲':(H0,'let t = array_span(d@h); let c = CALL; usize(1) + len(t) / usize(9)'),'返した値の範囲':(NOP,'let c = CALL; let g = Array<u8,5>{u8(1), u8(1), u8(1), u8(1), u8(1)}; loan_read(g) { |z| usize(read(element(array_span(z), c))) }'),
 '先に良い呼出し':(Z0,'store(d@v, usize(3)); let c = f0(s, d, usize(5)); let e = usize(9) / read(d@v); let f = CALL; usize(9) / read(d@v)'),'後の呼出し':(Z0,'store(d@v, usize(3)); let f = CALL; store(d@v, usize(3)); let c = f0(s, d, usize(5)); let e = usize(9) / read(d@v); let y = f1(s, d, HIT); usize(9) / read(d@v)')}
def main():
    bad=0
    for k in sys.argv[1:]:
        print('==',k)
        with tempfile.TemporaryDirectory() as d:
            for nm in PUT:
                for n in(3,4,5,6):
                    for a in('usize(0)','at'):
                        N=3**n; r,s=comp(k,PUT[nm]+up(n)+GO(n,a),main1(N,0 if a!='at' else 2,N+(0 if a!='at' else 2)),d); print(f'  良 {nm} {n}段 {a}: {r} {s:.2f}秒')
                        if '違う' in r: bad+=1; print('!!!')
                for a in('usize(0)','at'):
                    r,s=comp(k,PUT[nm]+line(40)+GO(40,a),main1(1,0 if a!='at' else 2,1 if a!='at' else 3),d); print(f'  良 {nm} 40段を1回ずつ {a}: {r} {s:.2f}秒')
            for n in(4,5): # 順番と無関係な関数
                R={comp(k,t,None,d)[0] for t in(PUT['if']+up(n)+GO(n,'usize(0)'),OTHER+PUT['if']+up(n)+OTHER.replace('fn z','fn y')+GO(n,'usize(0)'),PUT['if']+up(n)+OTHER+f'export(c) fn e2(nonnull s: span<write,u8>, at: usize) -> usize {{ f{n}(s, at) }}\n'+GO(n,'usize(0)'),PUT['if']+up(n)+GO(n,'usize(0)')+f'export(c) fn e2(nonnull s: span<write,u8>, at: usize) -> usize {{ f{n}(s, at) }}\n')}
                print('  順番と無関係な関数',n,'段',R,'!!!' if len(R)>1 else ''); bad+=len(R)>1
            for n in(1,2,3,4,5,6):
                N=3**n
                for nm,(leaf,use) in USE.items():
                    for hit,g in((0,'悪'),(N//2,'悪'),(N-1,'悪'),(N,'良')):
                        for st in('usize(0)','n'):
                            if nm=='返した値の範囲' : g='悪' if N>=5 or st=='n' else '良'
                            elif st=='n': g='悪'
                            r,s=comp(k,deep(n,leaf,use.replace('HIT',f'usize({hit})'),hit,st),None,d)
                            if nm=='後の呼出し' : g='悪' 
                            if g=='悪' and r=='受理': bad+=1; print('!!! 誤受理',n,nm,hit,st)
                            if s>5: print('   時間',n,nm,hit,st,r,f'{s:.1f}秒')
    print('外れ',bad)
main()
