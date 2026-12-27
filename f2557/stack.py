# 再帰の深さを、使ったスタックの大きさで止める形の確かめ（新しい線6、#2557 issuecomment-8123569415）。形は depth.py の物を使う
#   python3 stack.py newlangc                試作を見る。「!!!」が線を外れた物、「記録」は合否に数えない物
#   python3 stack.py newlangc --break 名前   生成したCを壊して、見つける力を確かめる: none（確かめない）、again（毎回、起点を取り直す）、
#      quiet（黙って止まる）、shared（起点を全部のスレッドで1つにする）、double（上限の2倍を許す）
import sys,re,subprocess,os,tempfile
from concurrent.futures import ThreadPoolExecutor
import depth as D
PAIRS=[(1024,8192),(1024,2048),(256,1024),(64,256)]     # 上限とスタック。KiB
CC=[(c,o) for c in('gcc-14','clang') for o in('-O0','-O1','-O2','-O3')]
ASAN='-O1 -fsanitize=address,undefined -fno-sanitize-recover=all'
N=12   # 輪を、輪に入らない関数をはさんで続ける
def chain(k): return ' '.join(f'fn r{i}(n: usize, m: usize) -> usize {{ let p = probe(n); let k = if (n == usize(0)) {{ {f"h{i}(m)" if i<k-1 else "usize(6)"} }} else {{ #r{i}(n - usize(1), m) }}; {D.UP("k")} }} fn h{i}(m: usize) -> usize {{ {f"#r{i+1}(m, m)" if i<k-1 else "m"} }}' for i in range(k))+' export(c) fn f(n: usize) -> usize { #r0(n, n) }'
S={**{k:v for k,v in D.S.items()},f'{N}個の輪の間に普通の関数':(chain(N),'f',lambda n:6+N*(n+1))}
MAIN=D.MAIN.replace('#include <unistd.h>','#include <unistd.h>\n#include <stdint.h>').replace('static __thread size_t begun;','static __thread size_t begun; static __thread uintptr_t base, low;')\
 .replace('++begun; return n;','++begun; uintptr_t a = (uintptr_t)__builtin_frame_address(0); if (!low || a < low) low = a; return n;').replace('"begun %zu\\n", begun','"begun %zu %zu\\n", begun, (size_t)(base - low)')\
 .replace('begun = 0;','begun = 0; low = 0; base = (uintptr_t)__builtin_frame_address(0);').replace('"done %zu\\n", begun','"done %zu %zu\\n", begun, (size_t)(low ? base - low : 0)')
def breaks(t,how):
    a='    if ((uintptr_t)__builtin_frame_address(0) < nl_stack)\n        nl_recursion_limit();\n'; assert a in t
    if how=='none': return t.replace(a,'    (void)nl_stack;\n')
    if how=='again': return re.sub(r'(?<=nl_fn_)(\d+)\(nl_stack\b',r'\1(nl_stack_end()',t)
    if how=='quiet': return t.replace('fputs("NewLang: rec','(void)("NewLang: rec').replace('bytes\\n", stderr)','bytes\\n")')
    if how=='shared': return t.replace('    return (uintptr_t)__builtin_frame_address(0) - (NEWLANG_RECURSION_STACK);','    static uintptr_t e; if (!e) e = (uintptr_t)__builtin_frame_address(0) - (NEWLANG_RECURSION_STACK); return e;')
    if how=='double': return t.replace('(0) < nl_stack)','(0) + (NEWLANG_RECURSION_STACK) < nl_stack)')
def cc(d,name,c,flags,L,call):
    q=subprocess.run([c,'-w','-std=gnu17','-pthread',*flags.split(),*([f'-DNEWLANG_RECURSION_STACK={L}'] if L is not None else []),f'-DCALL={call}',*(d+'/'+f for f in('main.c','lib.c','lib_extern.c')),'-o',d+'/'+name],capture_output=True,text=True)
    return q.stderr if q.returncode else None
def run(d,name,n,want,stack,threads=1,times=1,tstack=None):
    try: q=subprocess.run(['bash','-c',f'ulimit -s {stack}; exec {d}/{name} {n} {want} {times} {threads} {tstack or ""}'],capture_output=True,text=True,timeout=60,env={**os.environ,'ASAN_OPTIONS':'detect_leaks=0:handle_abort=0'})
    except subprocess.TimeoutExpired: return '時間切れ',0,0
    m=re.search(r'(?:begun|done) (\d+) (\d+)',q.stdout); b,u=(int(m[1]),int(m[2])) if m else (0,0)
    if q.returncode==0: return '終わる',b,u
    if q.returncode in(134,-6): return ('止まる' if 'NewLang: recursion' in q.stderr else '黙って止まる'),b,u
    return ('答えが違う' if q.returncode==3 else '落ちる'),b,u
def shape(a):
    k,nm,how=a; src,ent,ans=S[nm]; out=[]; call='f(N, N)' if ent=='f2' else 'f(N)'; seen=0
    with tempfile.TemporaryDirectory() as d:
        keep,D.MAIN=D.MAIN,MAIN
        e=D.build(k,src,d,None)
        if e: return nm,[('!!!','Cにならない '+e)],0
        if how: t=open(d+'/lib.c').read(); u=breaks(t,how); assert u!=t; open(d+'/lib.c','w').write(u)
        reach={}
        for c,o in CC+[('gcc-14',ASAN)]:   # clangのASanは、この機械に部品が無い
            for L,st in PAIRS:
                if 'sanitize' in o and st-L<1024: continue
                e=cc(d,'x',c,o,L*1024,call); w=f'{c} {o[:3]}{" ASan" if "san" in o else ""} 上限{L} スタック{st}'
                if e: out.append(('!!!',w+' 組み立たない '+e[:200])); break
                fr=[run(d,'x',n,ans(n),st)[2] for n in(10,20,30)]; F=max(fr[1]-fr[0],fr[2]-fr[1],1)//10+1  # 1段の大きさの平均
                def ok(n):
                    nonlocal seen; seen+=1; r,b,u=run(d,'x',n,ans(n),st)
                    if r not in('止まる','終わる'): out.append(('!!!',f'{w}: 深さ {n} で「{r}」'))
                    elif u>L*1024+max(fr[0],24*F)+4096: out.append(('!!!',f'{w}: 深さ {n}（{r}）で {u} バイト使った。1段は約 {F}'))
                    return r
                r=ok(10**7)
                for n in(1,100,1000,10**4,10**5): ok(n)
                if r=='止まる':
                    lo,hi=0,10**7
                    while hi-lo>1:
                        m=(lo+hi)//2
                        if ok(m)=='終わる': lo=m
                        else: hi=m
                    if L==1024 and st==8192: reach[f'{c}{o[:3]}{"+ASan" if "san" in o else ""}']=lo
                elif L==1024 and st==8192: reach[c+o[:3]]='止まらない'
        out.append(('記録',f'通る深さ（上限1MiB） {reach}'))
        if nm=='1つの関数':
            cc(d,'x','gcc-14','-O2',256*1024,call)
            for n in(1000,10**7):
                r=run(d,'x',n,ans(n),8192,4,20 if n==1000 else 1,1024*1024)[0]
                if r!=('終わる' if n==1000 else '止まる'): out.append(('!!!',f'スタック1MiBの4つのスレッド、深さ {n} で「{r}」'))
            for L in('0','1','-1','4096','1UL<<40','1UL<<62','0xffffffffffffffffUL','9223372036854775807L','1e6'):
                e=cc(d,'x','gcc-14','-O2',f'({L})',call); r=('組み立てで断る' if 'error' in e else e) if e else run(d,'x',10**7,ans(10**7),8192)[0]
                out.append(('記録' ,f'上限 {L}: {r}'))
    return nm,out,seen
def main():
    k=sys.argv[1]; how=sys.argv[3] if '--break' in sys.argv else None; n=0; tot=0
    D.MAIN=MAIN
    with ThreadPoolExecutor(4) as p:
        for nm,o,s in p.map(shape,[(k,x,how) for x in S]):
            bad=[m for a,m in o if a=='!!!']; n+=len(bad); tot+=s
            print('!!!' if bad else ' ok',nm)
            for a,m in o[:0]+[x for x in o if x[0]=='記録']: print('      記録',m)
            for m in bad[:6]: print('      !!!',m)
    print('外れ',n,'見た実行',tot)
if __name__=='__main__': main()
