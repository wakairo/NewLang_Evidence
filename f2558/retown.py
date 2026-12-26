# 出口が全部 return のくり返しで、外の持ち主を片付け忘れた道が1つも通らないか（PR 2562 が消した確認の代わりを見る）。
#   python3 retown.py [-v] newlangc…    正しい例は、確保を1つずつ失敗させてASan/LSanで動かす
import sys,re,subprocess,tempfile,itertools,collections
from concurrent.futures import ThreadPoolExecutor
D='struct Node { next: Option<ptr<Node>>, tag: u8 }\nstruct Box { d: HeapArray<u8>, n: u8 }\nsum Own { Have(HeapArray<u8>), Gone, }\n'
OWN={ # 仮引数、片付ける文、呼ぶ側（v を作り f(v,…) を呼ぶ）
'heap':('o: HeapArray<u8>','release_heap(o);','match try_heap_array<u8>(usize(2)) { None => { unit }, Some(v) => { CALL }, }'),
'box':('o: Box','let Box{d,n}=o; release_heap(d);','match try_heap_array<u8>(usize(2)) { None => { unit }, Some(h) => { let v=Box{d:h,n:u8(1)}; CALL }, }'),
'sum':('o: Own','match o { Have(z) => { release_heap(z); unit }, Gone => { unit }, };','match try_heap_array<u8>(usize(2)) { None => { unit }, Some(h) => { let v=Own::Have(h); CALL }, }'),
'backing':('o: OneBacking','let OneBacking{allocation,raw}=o; deallocate(allocation,raw);','match try_allocate_one<Node>() { None => { unit }, Some(v) => { CALL }, }'),
'domain':('o: LifetimeDomain','finalize_domain(o);','let v=lifetime_domain(); CALL'),
'alloc':('o: Allocation, r: Storage','deallocate(o,r);','match try_allocate_one<Node>() { None => { unit }, Some(b) => { let OneBacking{allocation,raw}=b; f(allocation,raw,C,usize(2)) }, }'),
}
WHERE={ # 出口の置き方：H＝途中の出口で片付ける文、E＝終わりの出口で片付ける文
'plain':'if (c) { H return unit; } else { unit }; continue(i + usize(1)); } else { E return unit; }',
'both-arms':'if (c) { H return unit; } else { E return unit; } } else { E return unit; }',
'match':'match k { None => { H return unit; }, Some(q) => { unit }, }; continue(i + usize(1)); } else { E return unit; }',
'match-last':'if (c) { H return unit; } else { unit }; continue(i + usize(1)); } else { match k { None => { E return unit; }, Some(q) => { E2 return unit; }, } }',
'nested-if':'if (c) { if (i < usize(1)) { H return unit; } else { E return unit; } } else { unit }; continue(i + usize(1)); } else { E return unit; }',
'late-local':'let z=i + usize(1); if (c) { H return unit; } else { unit }; let y=z; continue(y); } else { E return unit; }'}
S={}
for (o,(p,fin,mk)),(w,b) in itertools.product(OWN.items(),WHERE.items()):
    def add(n,h,e,e2=None,extra='',pre=''):
        x=re.sub(r'\b(E2|H|E)\b',lambda q:{'E2':fin if e2 is None else e2,'H':h,'E':e}[q[1]],b)
        call=mk.replace('CALL','f(v,C,usize(2))'); f=f'fn f({p}, c: bool, n: usize)->unit {{ let k=if (c) {{ Option<u8>::Some(u8(1)) }} else {{ Option<u8>::None }}; {pre} loop (i=usize(0)) {{ if (i < n) {{ {extra} {x} }} }}\n'
        S[f'{o}/{w}/{n}']=D+f+f'fn go(q: bool)->unit {{ {call.replace("C","q")} }}\nfn main()->unit {{ go(true); go(false); unit }}\n'
        if n.endswith('bad'): S[f'{o}/{w}/{n[:-4]}-nomain/bad']=D+f+'fn main()->unit { unit }\n'
    add('ok',fin,fin); add('forget-early/bad','',fin); add('forget-last/bad',fin,'')
    add('forget-all/bad','','',''); add('twice/bad',fin+fin,fin); add('before-loop/bad',fin,fin,pre=fin); add('each-lap/bad',fin,fin,extra=fin)
    if w=='match-last': add('forget-one-arm/bad',fin,fin,'')
    # 片付けた後で return の値を作る途中に使う、旧い名前を隠す
    if o=='heap':
        add('hidden/bad','let o=u8(1);',fin); add('use-after/bad',fin+' let s9=loan_read(o){|w| len(array_span(w))};',fin)
        add('own-local/bad','match try_heap_array<u8>(n) { None => { unit }, Some(l) => { release_heap(o); return unit; }, }; '+fin,fin)
        add('own-local/ok','match try_heap_array<u8>(n) { None => { unit }, Some(l) => { release_heap(l); release_heap(o); return unit; }, }; '+fin,fin)
        add('return-in-loan/bad','loan_read(o){|w| return unit; };',fin)
OOM='#include <stdlib.h>\nstatic int nl_k,nl_at=-1;\nstatic void*nl_m(size_t n){if(nl_at<0){const char*e=getenv("NLAT");nl_at=e?atoi(e):0;}return ++nl_k==nl_at?0:malloc(n);}\nstatic void*nl_c(size_t a,size_t b){if(nl_at<0){const char*e=getenv("NLAT");nl_at=e?atoi(e):0;}return ++nl_k==nl_at?0:calloc(a,b);}\n#define malloc nl_m\n#define calloc nl_c\n'
def run(k,t,ok):
    import os
    with tempfile.TemporaryDirectory() as d:
        open(d+'/i.nl','w').write(t); f=lambda *a,**e:subprocess.run(a,cwd=d,capture_output=True,text=True,env={**os.environ,**e}); q=f(k,'--check','i.nl')
        if q.returncode: m=re.search(r'\[([\w-]+)\]',q.stderr); return m[1] if m else 'CRASH'
        if f(k,'--emit-c17-to','o.c','i.nl').returncode: return 'OK Cにならない'
        c=open(d+'/o.c').read(); open(d+'/p.c','w').write(OOM+c)
        q=f('gcc-14','-std=c17','-O1','-w','-fsanitize=address,undefined,leak','-fno-sanitize-recover=all','p.c','-o','o')
        if q.returncode: return 'OK CCFAIL '+q.stderr[:100]
        for a in '01234':
            q=f('./o',NLAT=a)
            if q.returncode or q.stderr: return 'OK 壊れた '+a+q.stderr[:90]
        return 'OK'
if __name__=='__main__':
    V='-v' in sys.argv
    for k in [a for a in sys.argv[1:] if a[0]!='-']:
        c=collections.Counter(); w=collections.Counter()
        with ThreadPoolExecutor(4) as ex: R=list(ex.map(lambda x:run(k,x[1],0),S.items()))
        for n,r in zip(S,R):
            g=n.split('/')[-1]; ok=r[:2]=='OK'; c[g,'受理' if ok else '拒否']+=1; w[g,n.split('/')[0],r[:60]]+=1
            if V or ok and (g=='bad' or r!='OK'): print('!!!' if ok and (g=='bad' or r!='OK') else ' x ' if g=='ok' and not ok else '   ',n,r)
        print(k,len(S),dict(c)); [print('  ',*x,y) for x,y in sorted(w.items(),key=lambda z:-z[1]) if x[0]=='ok' or '-v' in sys.argv]
