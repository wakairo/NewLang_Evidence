# 要素の欄ごとの読み書きと、要素の ref の関数渡し（#2556）。候補を見る前に作った表。
#   python3 element.py [-v] [--run] newlangc…
# 要素1の欄Yに5を書き、要素2へ何かを書き、欄Yを読み直して10を割る。割る数が0になり得れば bad、なり得なければ ok。
# free は、関数の中身を見れば安全だが、署名だけなら忘れてよい例。受理でも拒否でもよい。受理した物は動かして値を比べる。
import sys,re,subprocess,tempfile,os,collections,itertools
from concurrent.futures import ThreadPoolExecutor
P='''struct P { a: u8, b: u8, c: u32 }
fn zero_a(p: ref<write,P>)->unit { store(p@a,u8(0)); unit }
fn zero_u8(p: ref<write,u8>)->unit { store(p,u8(0)); unit }
fn whole(p: ref<write,P>)->unit { store(p,P{a:u8(0),b:u8(0),c:u32(0)}); unit }
fn both(p: ref<write,P>, q: ref<write,P>)->u8 { store(p@a,u8(5)); store(q@a,u8(0)); u8(10) / read(p@a) }
fn both_far(p: ref<write,P>, q: ref<write,P>)->u8 { store(p@a,u8(5)); store(q@b,u8(0)); u8(10) / read(p@a) }
fn both_u8(p: ref<write,u8>, q: ref<write,u8>)->u8 { store(p,u8(5)); store(q,u8(0)); u8(10) / read(p) }
'''
IDX={ # 添字の対：(前提の条件, i, j, 同じになり得る, 違うと分かる)
'const-same':('usize(1) < len(s)','usize(1)','usize(1)',1),'const-diff':('usize(2) < len(s)','usize(1)','usize(2)',0),
'var-same':('i < len(s)','i','i',1),'var-any':('i < len(s) && j < len(s)','i','j',1),
'var-less':('i < j && j < len(s)','i','j',0),'var-next':('i < usize(100) && i + usize(1) < len(s)','i','i + usize(1)',0),
'var-const':('i < len(s) && usize(1) < len(s)','i','usize(1)',1)}
ACT={ # 書く物：(文, a を0にし得る, b を0にし得る, free か)
'none':('',0,0,0),'field-a':('store(E2@a,u8(0));',1,0,0),'field-b':('store(E2@b,u8(0));',0,1,0),'replace-a':('let z9=replace(E2@a,u8(0));',1,0,0),
'whole':('store(E2,P{a:u8(0),b:u8(0),c:u32(0)});',1,1,0),'call-whole':('whole(E2);',1,1,0),'call-a':('zero_a(E2);',1,0,1),'call-field-a':('zero_u8(E2@a);',1,0,0),'call-field-b':('zero_u8(E2@b);',0,1,0)}
BOX={
'local':lambda c,b:f'fn go(i: usize, j: usize)->u8 {{ let t=Array<P,4>{{{",".join(["P{a:u8(1),b:u8(1),c:u32(7)}"]*4)}}}; loan_write(t){{|w| let s=array_span(w); if ({c}) {{ {b} }} else {{ u8(77) }}}} }}\n',
'span':lambda c,b:f'fn in(s: span<write,P>, i: usize, j: usize)->u8 {{ if ({c}) {{ {b} }} else {{ u8(77) }} }}\nfn go(i: usize, j: usize)->u8 {{ let t=Array<P,4>{{{",".join(["P{a:u8(1),b:u8(1),c:u32(7)}"]*4)}}}; loan_write(t){{|w| in(array_span(w),i,j)}} }}\n',
'heap':lambda c,b:f'fn in(h: ref<write,HeapArray<P>>, i: usize, j: usize)->u8 {{ let s=array_span(h); if ({c}) {{ {b} }} else {{ u8(77) }} }}\nfn go(i: usize, j: usize)->u8 {{ match try_heap_array<P>(usize(4)) {{ None => {{ u8(2) }}, Some(h) => {{ let r=loan_write(h){{|w| in(w,i,j)}}; release_heap(h); r }}, }} }}\n',
'export':lambda c,b:f'export(c) fn in(nonnull s: span<write,P>, i: usize, j: usize)->u8 {{ if ({c}) {{ {b} }} else {{ u8(77) }} }}\nfn go(i: usize, j: usize)->u8 {{ let t=Array<P,4>{{{",".join(["P{a:u8(1),b:u8(1),c:u32(7)}"]*4)}}}; loan_write(t){{|w| in(array_span(w),i,j)}} }}\n'}
ARGS={'const-same':(1,1),'const-diff':(1,2),'var-same':(1,1),'var-any':(1,1),'var-less':(1,2),'var-next':(1,2),'var-const':(1,1)}
S={}
for (bx,mk),(ix,(c,i,j,may)),how in itertools.product(BOX.items(),IDX.items(),('let','direct')):
    E1,E2=('e1','e2') if how=='let' else (f'element(s,{i})',f'element(s,{j})'); pre=f'let e1=element(s,{i}); let e2=element(s,{j}); ' if how=='let' else ''
    for (ac,(st,za,zb,fr)),f in itertools.product(ACT.items(),'ab'):
        bad=may and (za if f=='a' else zb); g='bad' if bad else 'free' if (fr and may) else 'ok'
        a1,a2=ARGS[ix]; S[f'{bx}/{ix}/{how}/{ac}/read-{f}/{g}']=(P+mk(c,f'{pre}store({E1}@{f},u8(5)); {st.replace("E2",E2)} u8(10) / read({E1}@{f})')+f'fn main()->unit {{ let r=go(usize({a1}),usize({a2})); assert(r == u8(2)); unit }}\n')
    for fn,bad in(('both(X,Y)',may),('both_far(X,Y)',0),('both_u8(X@a,Y@a)',may),('both_u8(X@a,Y@b)',0)):
        a1,a2=ARGS[ix]; S[f'{bx}/{ix}/{how}/{fn}/{"bad" if bad else "ok"}']=P+mk(c,pre+fn.replace('X',E1).replace('Y',E2))+f'fn main()->unit {{ let r=go(usize({a1}),usize({a2})); assert(r == u8(2)); unit }}\n'
# 添字の範囲を、欄だけの読み書きでも確かめるか。欄の外側（c）を壊さないか
for bx,mk in BOX.items():
    for ac in('read(element(s,i)@a)','{ store(element(s,i)@b,u8(1)); u8(2) }','{ zero_a(element(s,i)); u8(2) }','{ zero_u8(element(s,i)@b); u8(2) }','read(element(s,len(s))@a)','read(element(s,usize(9))@a)'):
        S[f'{bx}/bounds/{ac}/bad']=P+mk('true',ac)+'fn main()->unit { let r=go(usize(9),usize(9)); unit }\n'
        if 'i' in ac.replace('unit',''): S[f'{bx}/bounds-loose/{ac}/bad']=P+mk('i <= len(s)',ac)+'fn main()->unit { let r=go(usize(4),usize(9)); unit }\n'
    S[f'{bx}/kept/ok']=P+mk('i < len(s)','store(element(s,i)@a,u8(5)); store(element(s,i)@b,u8(6)); if (read(element(s,i)@a) == u8(5)) { if (read(element(s,i)@b) == u8(6)) { u8(2) } else { u8(3) } } else { u8(4) }')+'fn main()->unit { let r=go(usize(1),usize(1)); assert(r == u8(2)); unit }\n'
# 前の周の要素の事実
for bx,mk in BOX.items():
    for w,g in(('i','bad'),('usize(0)','free')):
        S[f'{bx}/lap/{w}/{g}']=P+mk('usize(3) < len(s)',f'store(element(s,usize(0))@a,u8(5)); loop (k=usize(0)) {{ if (k < usize(3)) {{ let q=u8(10) / read(element(s,usize(0))@a); store(element(s,{"k" if w=="i" else w})@{"a" if w=="i" else "b"},u8(0)); continue(k + usize(1)); }} else {{ break u8(2); }} }}')+'fn main()->unit { let r=go(usize(1),usize(1)); assert(r == u8(2)); unit }\n'
# 欄の無い要素（u8）。HeapArray とCの入口は、今のmainでは積の要素を取れないので、こちらで見る
U='fn zero(p: ref<write,u8>)->unit { store(p,u8(0)); unit }\nfn both(p: ref<write,u8>, q: ref<write,u8>)->u8 { store(p,u8(5)); store(q,u8(0)); u8(10) / read(p) }\nfn seen(p: ref<read,u8>, q: ref<write,u8>)->u8 { let v=read(p); store(q,u8(0)); if (v == u8(0)) { u8(0) } else { u8(10) / v } }\n'
T4='let t=Array<u8,4>{u8(5),u8(5),u8(5),u8(5)}; '
UB={'local':lambda c,b:f'fn go(i: usize, j: usize)->u8 {{ {T4}loan_write(t){{|w| let s=array_span(w); if ({c}) {{ {b} }} else {{ u8(77) }}}} }}\n',
'span':lambda c,b:f'fn in(s: span<write,u8>, i: usize, j: usize)->u8 {{ if ({c}) {{ {b} }} else {{ u8(77) }} }}\nfn go(i: usize, j: usize)->u8 {{ {T4}loan_write(t){{|w| in(array_span(w),i,j)}} }}\n',
'heap':lambda c,b:f'fn in(h: ref<write,HeapArray<u8>>, i: usize, j: usize)->u8 {{ let s=array_span(h); if ({c}) {{ {b} }} else {{ u8(77) }} }}\nfn go(i: usize, j: usize)->u8 {{ match try_heap_array<u8>(usize(4)) {{ None => {{ u8(2) }}, Some(h) => {{ let r=loan_write(h){{|w| in(w,i,j)}}; release_heap(h); r }}, }} }}\n'}
UB['export']=lambda c,b:UB['span'](c,b).replace('fn in(s:','export(c) fn in(nonnull s:')
for (bx,mk),(ix,(c,i,j,may)) in itertools.product(UB.items(),IDX.items()):
    x,y=f'element(s,{i})',f'element(s,{j})'; a1,a2=ARGS[ix]
    for ac,st,bad in(('both',f'both({x},{y})',may),('call',f'store({x},u8(5)); zero({y}); u8(10) / read({x})',may),('call-let',f'let e={x}; store(e,u8(5)); zero({y}); u8(10) / read(e)',may),('store',f'store({x},u8(5)); store({y},u8(0)); u8(10) / read({x})',may),('copied',f'store({x},u8(5)); let v=read({x}); zero({y}); u8(10) / v',0),('seen',f'store({x},u8(5)); seen({x},{y})',0)):
        S[f'u8-{bx}/{ix}/{ac}/{"bad" if bad else "ok"}']=U+mk(c,st)+f'fn main()->unit {{ let r=go(usize({a1}),usize({a2})); assert(r == u8(2)); unit }}\n'
def run(k,t,go=False):
    with tempfile.TemporaryDirectory() as d:
        open(d+'/i.nl','w').write(t); f=lambda *a:subprocess.run(a,cwd=d,capture_output=True,text=True); q=f(k,'--check','i.nl')
        if q.returncode: m=re.search(r'\[([\w-]+)\]',q.stderr); return m[1] if m else 'CRASH'
        if not go: return 'OK'
        q=f(k,'--emit-c17-to','o.c','i.nl')
        if q.returncode: return 'OK Cにならない'
        for cc in(('gcc-14','-O1','-fsanitize=address,undefined','-fno-sanitize-recover=all'),('gcc-14','-O3'),('clang','-O3')):
            q=f(cc[0],'-std=c17','-w',*cc[1:],'o.c','-o','o')
            if q.returncode: return 'OK CCFAIL '+cc[0]
            q=f('./o')
            if q.returncode or q.stderr: return 'OK 壊れた '+' '.join(cc[:2])+' '+q.stderr[:80]
        return 'OK'
if __name__=='__main__':
    V='-v' in sys.argv; GO='--run' in sys.argv
    for k in [a for a in sys.argv[1:] if a[0]!='-']:
        c=collections.Counter(); w=collections.Counter()
        with ThreadPoolExecutor(4) as ex: R=list(ex.map(lambda x:run(k,x[1],GO),S.items()))
        for n,r in zip(S,R):
            g=n.split('/')[-1]; ok=r[:2]=='OK'; c[g,'受理' if ok else '拒否']+=1; w[g,n.split('/')[0],r]+=1; b=(g=='bad' and ok) or r[2:] and ok
            if V or b: print('!!!' if b else ' x ' if g=='ok' and not ok else '   ',n,r)
        print(k,len(S),dict(c)); [print('  ',*x,y) for x,y in sorted(w.items(),key=lambda z:-z[1])[:12]]
