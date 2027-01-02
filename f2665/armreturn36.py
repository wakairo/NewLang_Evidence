#!/usr/bin/env python3
"""#2710 の軸：分かれ道（if、コピーの直和、持ち主の直和2種、HeapArrayの直和、確保2種、くり返し）の腕からの早い return を、本体を開く呼ぶ側が見落とすか。
usage: armreturn36.py [-nN] コンパイラ…｜show 番号　　誤受理は、基準と比べずに版ごとに数える
軸：形（1つ、腕Aの中、腕Bの中、続けて2つ）× 種類 × return の置き場所（2つまで）× 悪い所 × 観る物（結果、番号、link）× 呼ぶ側で守るか × 片付けの順 × いつも戻る腕 × 値を返す分かれ道"""
import sys,itertools,subprocess,collections,os,tempfile
from concurrent.futures import ThreadPoolExecutor
PRE='''struct N { k: u8, next: Option<ptr<N>> }
struct Own { r: ptr<N>, a: Allocation, d: LifetimeDomain }
sum Maybe { No, Yes(Own), }
sum Two { L(Own), R(Own), }
sum Heap { Nh, Yh(HeapArray<u8>), }
fn end(o: Own) -> unit { let Own { r, a, d } = o; let e = loan_exclusive_read(d) { |w| destroy(r, w) }; deallocate(a, erase_slot<N>(e)); finalize_domain(d) }
fn own(g: OneBacking) -> Own { let OneBacking { allocation, raw } = g; let d = lifetime_domain(); let s = into_slot<N>(raw); let p = loan_read(d) { |t| initialize(s, N { k: u8(1), next: Option<ptr<N>>::None }, t) }; loan_read(d) { |t| let w = ref_from_ptr(write, p, t); store(w@next, Option<ptr<N>>::Some(p)) }; Own { r: p, a: allocation, d: d } }
fn dropm(m: Maybe) -> unit { match m { No => { unit }, Yes(x) => { end(x) }, } }
fn dropt(m: Two) -> unit { match m { L(x) => { end(x) }, R(x) => { end(x) }, } }
fn droph(m: Heap) -> unit { match m { Nh => { unit }, Yh(x) => { release_heap(x) }, } }
'''
K=['if','copy','own','two','hsum','alloc','heap','loop']
P={'own':('m: Maybe','dropm(m);'),'two':('t: Two','dropt(t);'),'hsum':('h: Heap','droph(h);'),'copy':('z: Option<u8>',''),'if':('b: bool','')}
GO={'own':('gm: OneBacking','let xm = own(gm); let m = if (b) { end(xm); Maybe::No } else { Maybe::Yes(xm) };','m'),'two':('gt: OneBacking','let xt = own(gt); let t2 = if (b) { Two::L(xt) } else { Two::R(xt) };','t2'),
 'hsum':('gh: HeapArray<u8>','let h = if (b) { release_heap(gh); Heap::Nh } else { Heap::Yh(gh) };','h'),'copy':('zz: bool','let z = if (zz) { Option<u8>::Some(u8(1)) } else { Option<u8>::None };','z'),'if':('bb: bool','','bb')}
OBS={'結果':('',9,'v'),'番号':('store(w@k, u8(9)); ',1,'loan_read(d) { |t| let w = ref_from_ptr(read, p, t); read(w@k) }'),
 'link':('store(w@next, Option<ptr<N>>::None); ',1,'match loan_read(d) { |t| let w = ref_from_ptr(read, p, t); read(w@next) } { None => { u8(9) }, Some(q) => { u8(1) }, }')}
def rows():
    S=['1A','1B','2A','2B','末']
    for form in('1','A','B','続'):
        for k1 in K:
            for k2 in (K if form!='1' else [None]):
                if k2==k1 and k1 in('own','two','hsum','copy','if'): continue
                if 'loop'==k1 and k2 in P and P[k2][1] and form!='続': continue     # くり返しの中で外の持ち主は片付けられない
                s=[x for x in S if k2 or x[0]!='2']
                for n in(1,2):
                    for ss in itertools.combinations(s,n):
                        for bad in (None,)+ss:
                            for obs in OBS:
                                for late in(0,1):
                                    for always in(None,'1A','1B'):
                                        if always and (k1=='loop' or always in ss): continue
                                        for tail in((0,1) if form!='続' else (0,)):
                                            for g in((0,1) if bad else (0,)): yield(form,k1,k2,ss,bad,obs,late,always,tail,g)
def text(r):
    form,k1,k2,ss,bad,obs,late,always,tail,g=r; E,back,idx=OBS[obs]
    def ret(live,b): return ' '.join(live)+' '+(f'{E}return u8({back});' if b else 'return u8(1);')
    def site(n,live): return f'if (c == u8({["1A","1B","2A","2B","末"].index(n)})) {{ {ret(live,n==bad)} }} else {{ unit }}; ' if n in ss else ''
    def br(k,lv,live,inner,vals):          # live：外側でまだ生きている物の片付け
        def arm(n,clean):
            nm=f'{lv}{n}'; rest=[x for x in live if not(inner and x==P.get(inner,('',''))[1])]
            s='' if late or not clean else clean+' '; here=live+([clean] if clean and late else [])
            s+=site(nm,here)
            if inner and form==n: s+=br(inner,'2',[x for x in here if x!=P.get(inner,('',''))[1]],None,('unit','unit'))+'; '
            elif inner and form in 'AB' and P.get(inner,('',''))[1]: s+=P[inner][1]+' '
            if nm==always: return s+ret([x for x in here if not(inner and form in 'AB' and x==P.get(inner,('',''))[1])],False)
            if clean and late: s+=clean+' '
            return s+vals['AB'.index(n)]
        if k=='if': return f'if (b) {{ {arm("A","")} }} else {{ {arm("B","")} }}'
        if k=='copy': return f'match z {{ None => {{ {arm("A","")} }}, Some(v) => {{ {arm("B","")} }}, }}'
        if k=='own': return f'match m {{ No => {{ {arm("A","")} }}, Yes(x) => {{ {arm("B","end(x);")} }}, }}'
        if k=='two': return f'match t {{ L(x) => {{ {arm("A","end(x);")} }}, R(x) => {{ {arm("B","end(x);")} }}, }}'
        if k=='hsum': return f'match h {{ Nh => {{ {arm("A","")} }}, Yh(x) => {{ {arm("B","release_heap(x);")} }}, }}'
        q=f'q{lv}'
        if k=='alloc': return f'match try_allocate_one<u8>() {{ None => {{ {arm("A","")} }}, Some({q}) => {{ let OneBacking {{ allocation: a{q}, raw: r{q} }} = {q}; {arm("B",f"deallocate(a{q}, r{q});")} }}, }}'
        if k=='heap': return f'match try_heap_array<u8>(usize(2)) {{ None => {{ {arm("A","")} }}, Some({q}) => {{ {arm("B",f"release_heap({q});")} }}, }}'
        a,b=arm('A',''),arm('B',''); va,vb=vals
        return f'loop (i{lv} = u8(0)) {{ if (i{lv} < u8(2)) {{ {a[:len(a)-len(va)]}continue(i{lv} + u8(1)); }} else {{ {b[:len(b)-len(vb)]}break {vb}; }} }}'
    ks=[k for k in(k1,k2) if k in P]; own=lambda k:[P[k][1]] if k in P and P[k][1] else []
    if form=='続': B=br(k1,'1',own(k2),None,('unit','unit'))+'; '+br(k2,'2',[],None,('unit','unit'))+'; '+site('末',[])+'u8(2)'
    else:
        B=br(k1,'1',own(k2),k2,('u8(2)','u8(3)') if tail else ('unit','unit'))
        B=('let e = '+B+'; '+site('末',[])+'e') if tail else B+'; '+site('末',[])+'u8(2)'
    use='read(element(array_span(s), usize(i)))'; use=f'if (i < u8(4)) {{ {use} }} else {{ i }}' if g else use
    return PRE+f'''fn f({"".join(P[k][0]+", " for k in ks)}w: ref<write,N>, c: u8) -> u8 {{ {B} }}
fn go({"".join(GO[k][0]+", " for k in ks)}g: OneBacking, b: bool, c: u8) -> u8 {{ let Own {{ r: p, a, d }} = own(g); {" ".join(GO[k][1] for k in ks)}
  let v = loan_read(d) {{ |t| f({"".join(GO[k][2]+", " for k in ks)}ref_from_ptr(write, p, t), c) }}; let i = {idx}; let a4 = Array<u8, 4> {{ u8(0), u8(1), u8(2), u8(3) }};
  let got = loan_read(a4) {{ |s| {use} }}; end(Own {{ r: p, a: a, d: d }}); got }}
fn main() -> unit {{ unit }}
'''
def main():
    A=sys.argv[1:]; R=list(rows())
    if A[0]=='show': print(R[int(A[1])]); print(text(R[int(A[1])])); return
    n=int(A.pop(0)[2:]) if A[0].startswith('-n') else 1; I=range(0,len(R),n); T=tempfile.mkdtemp(dir='/dev/shm')
    def one(i):
        p=f'{T}/{i}.nl'; open(p,'w').write(text(R[i])); o=[]
        for c in A:
            q=subprocess.run([c,'--check',p],capture_output=True,text=True); o.append('受理' if q.returncode==0 else q.stderr.split('[')[1].split(']')[0] if '[' in q.stderr else 'code%d'%q.returncode)
        os.unlink(p); return i,o
    with ThreadPoolExecutor(os.cpu_count()) as e: Z=list(e.map(one,I))
    os.rmdir(T); isbad=lambda i:R[i][4] and not R[i][9]; print(len(Z),'本、悪',sum(bool(isbad(i)) for i,_ in Z))
    for j,c in enumerate(A):
        W=[i for i,o in Z if isbad(i) and o[j]=='受理']; L=[i for i,o in Z if not isbad(i) and o[0]=='受理'!=o[j]]
        print(c,'!!! 誤受理',len(W),W[:6],dict(collections.Counter((R[i][1],R[i][2],R[i][0]) for i in W).most_common(6)),'失う良',len(L),L[:5],'新しい良',sum(not isbad(i) and o[j]=='受理'!=o[0] for i,o in Z)); print('   ',collections.Counter(('悪' if isbad(i) else '良',o[j]) for i,o in Z).most_common(9))
main()
