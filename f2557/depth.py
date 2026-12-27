# 再帰（A17、#2557）の深さの確かめ。試作を見る前（2026-12-27）に書いた。
#   python3 depth.py newlangc                試作を見る。「!!!」が線を外れた物、「記録」は合否に数えない物
#   python3 depth.py newlangc --self 直し方  道具を確かめる（再帰をまだ断る版で）。輪の呼出しをCの関数に替え、Cの側で深さを数える
#      直し方: good（正しい）、none（数えない）、leak（戻る時に減らさない）、global（全部のスレッドで1つの変数）、
#              late（本体を始めてから止まる）、quiet（何も書かずに止まる）、each（輪の関数ごとに別に数え、上限も倍になる）
# Pankの関数を --emit-c-library でCにし、Cの main から深さ n を渡して呼ぶ。probe は、始まった本体の数を数える
import sys,re,subprocess,os,tempfile
from concurrent.futures import ThreadPoolExecutor
UP=lambda k:f'if ({k} < usize(1000000000)) {{ {k} + usize(1) }} else {{ {k} }}'
R='usize(0) } else { '
def arr(words,name,body):   # 1段ごとに words 語の配列を持ち、戻った後に読む
    return f'let g = Array<usize,{words}>{{{", ".join(["n"]*words)}}}; {body} loan_read(g) {{ |z| let v = read(element(array_span(z), usize({words-1}))); if (v == n) {{ {name} }} else {{ usize(7) }} }}'
BLK='fn blk(n: usize) -> Array<usize,512> { Array<usize,512>{'+', '.join(['n']*512)+'} } '
BIG=lambda c:' '.join(f'let g{i} = blk(n);' for i in range(c))+' '
LAST=lambda x,c:' '.join(f'let v{i} = loan_read(g{i}) {{ |z| read(element(array_span(z), usize(511))) }};' for i in range(c))+f' if ({" && ".join(f"v{i} == n" for i in range(c))}) {{ {x} }} else {{ usize(9) }}'
# 名前: (Pankの関数, 入口, 正しい答え)。#f( が輪の呼出し
S={
'1つの関数':('fn f(n: usize) -> usize { let p = probe(n); let k = if (n == usize(0)) { '+R+'#f(n - usize(1)) }; '+UP('k')+' }','f',lambda n:n+1),
'最後に呼ぶだけ':('fn f(n: usize) -> usize { let p = probe(n); if (n == usize(0)) { usize(7) } else { #f(n - usize(1)) } }','f',lambda n:7),
'互いに呼ぶ3つ':(' '.join(f'fn {a}(n: usize) -> usize {{ let p = probe(n); let k = if (n == usize(0)) {{ {R}#{b}(n - usize(1)) }}; {UP("k")} }}' for a,b in('fg','gh','hf')),'f',lambda n:n+1),
'1段に1KiBの配列':('fn f(n: usize) -> usize { let p = probe(n); '+arr(128,'k','let k = if (n == usize(0)) { '+R+'#f(n - usize(1)) };')+' }','f',lambda n:0),
'1段に4KiBの配列':('fn f(n: usize) -> usize { let p = probe(n); '+arr(512,'k','let k = if (n == usize(0)) { '+R+'#f(n - usize(1)) };')+' }','f',lambda n:0),
'1段に16KiBの配列':(BLK+'fn f(n: usize) -> usize { let p = probe(n); '+BIG(4)+'let k = if (n == usize(0)) { '+R+'#f(n - usize(1)) }; '+LAST('k',4)+' }','f',lambda n:0),
'輪の底で8KiBの普通の関数':(BLK+'fn low(n: usize) -> usize { '+BIG(2)+LAST('usize(7)',2)+' } fn f(n: usize) -> usize { let p = probe(n); if (n == usize(0)) { low(n) } else { #f(n - usize(1)) } }','f',lambda n:7),
'5つの輪が続く':(' '.join(f'fn {a}(n: usize, m: usize) -> usize {{ let p = probe(n); if (n == usize(0)) {{ {f"#{b}(m, m)" if b else "usize(7)"} }} else {{ #{a}(n - usize(1), m) }} }}' for a,b in zip('fghij','ghij ') for b in[b.strip()]),'f2',lambda n:7),
}
T={  # 深さは小さいが、呼出しの数が多い。止まってはいけない
'木の形':('fn f(n: usize) -> usize { let p = probe(n); if (n < usize(2)) { n } else { let a = #f(n - usize(1)); let b = #f(n - usize(2)); if (a < usize(1000000000)) { if (b < usize(1000000000)) { a + b } else { a } } else { a } } }','f',24,46368,1),
'くり返しの中で早く戻る':('fn f(n: usize) -> usize { let p = probe(n); if (n == usize(0)) { return usize(1); } else { unit }; let m = n - usize(1); loop (i = usize(0)) { if (i < usize(4)) { let k = #f(m); if (k == usize(1)) { return k; } else { unit }; continue(i + usize(1)); } else { break unit; } }; usize(9) }','f',5,1,100000),
'MATCHの腕で早く戻る':('fn f(n: usize) -> Option<usize> { let p = probe(n); if (n == usize(0)) { return Option<usize>::None; } else { unit }; let r = #f(n - usize(1)); match r { None => { return Option<usize>::None; }, Some(k) => { Option<usize>::Some(k) }, } } export(c) fn e(n: usize) -> usize { match f(n) { None => { usize(1) }, Some(k) => { k }, } }','e',5,1,100000),
}
MAIN=r'''
#include <stdio.h>
#include <stdlib.h>
#include <signal.h>
#include <string.h>
#include <pthread.h>
#include <unistd.h>
#include "lib.h"
#include "h.h"
static __thread size_t begun; static size_t N, WANT, TIMES;
size_t probe(size_t n) { ++begun; return n; }
static void tell(int s) { (void)s; char b[60]; int k = snprintf(b, 60, "begun %zu\n", begun); if (write(1, b, (size_t)k)) {} }
static void *work(void *p) { for (size_t i = 0; i < TIMES; ++i) { begun = 0; size_t r = CALL; if (r != WANT) { printf("answer %zu\n", r); exit(3); } } return p; }
int main(int c, char **v) { (void)c; signal(SIGABRT, tell); N = strtoull(v[1], 0, 10); WANT = strtoull(v[2], 0, 10); TIMES = strtoull(v[3], 0, 10);
  int t = atoi(v[4]); if (t < 2) work(0); else { pthread_t h[8]; pthread_attr_t a; pthread_attr_init(&a); if (v[5]) pthread_attr_setstacksize(&a, strtoull(v[5], 0, 10));
    for (int i = 0; i < t; ++i) pthread_create(&h[i], &a, work, 0); for (int i = 0; i < t; ++i) pthread_join(h[i], 0); }
  printf("done %zu\n", begun); return 0; }
'''
BAD=lambda how,names:'\n'.join(f'''size_t {("" if how!="global" else "")}again_{n}({a}) {{ {"static __thread size_t depth;" if how=="each" else ""} {"if (depth >= %s) { %s %s abort(); }"%(L,"probe(0);" if how=="late" else "",'' if how=="quiet" else 'fputs("NewLang: too deep\\n", stderr);') if how!="none" else ""} ++depth; size_t r = {n}({b}); {"" if how=="leak" else "--depth;"} return r; }}''' for n,a,b,L in names)
def build(k,src,d,how):
    names=[x for x in re.findall(r'(?<![\w#])fn (\w+)\(([^)]*)\) -> usize',src)]; src=re.sub(r'(?<!\) )\bfn (?!blk)','export(c) fn ',src) if how else src
    opt='-> Option' in src
    if how and opt: return 'この道具の確かめでは作れない'
    if not how and 'export(c)' not in src: src=re.sub(r'\bfn f\(','export(c) fn f(',src)
    rec=[(n,len(a.split(','))) for n,a in names if f'#{n}(' in src]
    decl='unchecked extern(c) fn probe(n: usize) -> usize;\n'; h='#include <stddef.h>\nsize_t probe(size_t n);\n'; c=MAIN
    if how:
        for n,z in rec: decl+=f'unchecked extern(c) fn again_{n}({", ".join(f"a{i}: usize" for i in range(z))}) -> usize;\n'; h+=f'size_t again_{n}({", ".join(f"size_t a{i}" for i in range(z))});\n'
        c+=('static size_t depth;\n' if how=='global' else '' if how=='each' else 'static __thread size_t depth;\n')+BAD(how,[(n,', '.join(f'size_t a{i}' for i in range(z)),', '.join(f'a{i}' for i in range(z)),1000) for n,z in rec])
    src=decl+src.replace('#','again_' if how else ''); open(d+'/a.nl','w').write(src+'\n'); open(d+'/h.h','w').write(h); open(d+'/main.c','w').write(c)
    q=subprocess.run([k,'--emit-c-library',d+'/lib',d+'/a.nl','--c-header',d+'/h.h'],capture_output=True,text=True)
    return q.stderr.split('\n')[0] if q.returncode else None
FL={'O0':['-O0'],'O2':['-O2'],'O3':['-O3'],'ASan':['-O1','-fsanitize=address,undefined','-fno-sanitize-recover=all'],'TSan':['-O1','-fsanitize=thread']}
def cc(d,o,call):
    q=subprocess.run(['gcc-14','-w','-std=gnu17','-pthread',*FL[o],f'-DCALL={call}',*(d+'/'+f for f in('main.c','lib.c','lib_extern.c')),'-o',d+'/'+o],capture_output=True,text=True); assert q.returncode==0,q.stderr[:900]
def run(d,o,n,want,times=1,threads=1,stack=8192,tstack=None):
    cmd=f'ulimit -s {stack}; exec '+('setarch -R ' if o=='TSan' else '')+f'{d}/{o} {n} {want} {times} {threads} {tstack or ""}'
    try: q=subprocess.run(['bash','-c',cmd],capture_output=True,text=True,timeout=60,env={**os.environ,'ASAN_OPTIONS':'detect_leaks=0:handle_abort=0'})
    except subprocess.TimeoutExpired: return '時間切れ',0
    m=re.search(r'(begun|done|answer) (\d+)',q.stdout); b=int(m[2]) if m else 0
    if q.returncode==0: return '終わる',b
    if q.returncode in(134,-6) and 'ThreadSan' not in q.stderr: return ('止まる' if 'NewLang' in q.stderr else '黙って止まる'),b
    if 'data race' in q.stderr: return '競合',b
    if q.returncode==3: return '答えが違う',b
    return '落ちる',b      # スタックがあふれた
def shape(k,nm,how):
    src,ent,ans=S[nm]; out=[]; call='f(N, N)' if ent=='f2' else 'f(N)'
    with tempfile.TemporaryDirectory() as d:
        e=build(k,src,d,how)
        if e: return nm,[('!!!','Cにならない '+e)]
        lim={}
        for o in('O0','O2','O3','ASan'):
            cc(d,o,call); r,b=run(d,o,10**7,ans(10**7))
            big='16KiBの配列' in nm or '4KiB' in nm and o!='O2'
            if r!='止まる': out.append(('記録' if big else '!!!',f'{o}: 深さ1千万で「{r}」（始まった本体 {b}）')); continue
            lo,hi=0,10**7           # 通る深さの上限を探す
            while hi-lo>1:
                m=(lo+hi)//2; r,_=run(d,o,m,ans(m))
                if r=='終わる': lo=m
                else: hi=m
            t=run(d,o,hi,ans(hi)); g=run(d,o,lo,ans(lo)); lim[o]=lo
            if t[0]!='止まる': out.append(('!!!',f'{o}: 深さ {hi} で「{t[0]}」'))
            extra=t[1]-g[1]     # 止まった時に、通る深さより多くの本体が始まっていないか
            if '5つ' not in nm and extra>(2 if '互い' in nm else 0): out.append(('!!!',f'{o}: 断る前に本体が始まる（{g[1]} の後で {t[1]}）'))
            if lo<200 and '5つ' not in nm: out.append(('!!!',f'{o}: 深さ200に届かない（{lo}）'))
        if len(set(lim.values()))>1: out.append(('!!!',f'上限が最適化で変わる {lim}'))
        out.append(('記録',f'通る深さ {lim}'))
        for st in(1024,256,64):
            r,_=run(d,'O2',10**7,ans(10**7),stack=st); r0,_=run(d,'O0',10**7,ans(10**7),stack=st)
            out.append(('記録',f'スタック {st}KiB: O2「{r}」 O0「{r0}」'))
        if nm=='1つの関数' and lim:
            n=min(lim.values())
            cc(d,'TSan',call)
            for o in('O2','TSan'):
                r,_=run(d,o,n,ans(n),times=300,threads=4)
                if r!='終わる': out.append(('!!!',f'{o}: 4つのスレッドで同時に呼ぶと「{r}」'))
            r,_=run(d,'O2',n,ans(n),times=20)
            if r!='終わる': out.append(('!!!',f'続けて20回呼ぶと「{r}」'))
            t=re.search(r'^size_t f\((.*)\);',open(d+'/lib.h').read(),re.M)
            if not t or t[1]!='size_t n': out.append(('!!!','export(c) の宣言に深さが出る '+str(t and t[0])))
    return nm,out
def many(k,nm,how):
    src,ent,n,want,times=T[nm]
    with tempfile.TemporaryDirectory() as d:
        e=build(k,src,d,how)
        if e: return nm,[('記録' if how else '!!!',e)]
        cc(d,'O2',f'{ent}(N)'); r,_=run(d,'O2',n,want,times)
        return nm,[] if r=='終わる' else [('!!!',f'浅いのに「{r}」')]
def main():
    k=sys.argv[1]; how=sys.argv[3] if '--self' in sys.argv else None
    with ThreadPoolExecutor(4) as p: R=[*p.map(lambda n:shape(k,n,how),S),*p.map(lambda n:many(k,n,how),T)]
    for nm,o in R:
        print('!!!' if any(a=='!!!' for a,_ in o) else ' ok',nm)
        for a,m in o: print('     ',a,m)
    print('外れ',sum(a=='!!!' for _,o in R for a,_ in o))
if __name__=='__main__': main()
