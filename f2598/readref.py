"""再帰で、読取り専用の ref<read,struct> を渡す変更（#2557、第20回）。候補を見る前に固定した。
python3 readref.py newlangc [-v]
a は読取り専用。b などは、a の中のどこかを書ける別の引数。W が b から書く。X は a から読んで、0でないと確かめた後に、もう一度読んで割る。
  悪：W があり、呼ぶ側が同じ場所を渡す。必ず断る（受理は誤受理）
  無：W が無い。受理が目標（a からは書けないと、署名だけで言える）
  単：b を取らない（D6 と D4 は無い）。受理が目標。署名に書ける引数が1つも無い
  別：W があるが、別の物を渡す。どちらの答えでもよい（定義は全部の重なりで検査するため）。数だけ見る"""
import sys,re,itertools,subprocess,tempfile,collections
from concurrent.futures import ThreadPoolExecutor
D='''struct P { i: usize, j: usize }
struct S { p: P, used: usize }
struct T { data: HeapArray<usize>, used: usize }
struct TP { data: HeapArray<P>, p: P }
struct T2 { t: T, k: usize }
struct Node { next: Option<ptr<Node>>, payload: usize }
'''
MK={'S':('let # = S { p: P { i: usize(5), j: usize(5) }, used: usize(5) };',''),
'T':('match try_heap_array<usize>(usize(4)) { None => { unit }, Some(h#) => { let # = T { data: h#, used: usize(5) };',' let T { data, used } = #; release_heap(data); unit }, };'),
'TP':('match try_heap_array<usize>(usize(4)) { None => { unit }, Some(hx#) => { release_heap(hx#); match try_heap_array_init<P>(usize(4), P { i: usize(5), j: usize(5) }) { None => { unit }, Some(h#) => { let # = TP { data: h#, p: P { i: usize(5), j: usize(5) } };',' let TP { data, p } = #; release_heap(data); unit }, }; unit }, };'),
'T2':('match try_heap_array<usize>(usize(4)) { None => { unit }, Some(h#) => { let # = T2 { t: T { data: h#, used: usize(5) }, k: usize(5) };',' let T2 { t: tt, k } = #; let T { data, used } = tt; release_heap(data); unit }, };')}
el=lambda o:f'let s = array_span({o}@data); if (usize(1) < len(s)) {{ let e = element(s, usize(1)); % }} else {{ unit }};'
# 名前, a の型, 書く引数, 書く文, a から読む場所（前置き %＝続き、式）, 同じ場所の渡し方（z から）
L=[
('数の欄、持ち主なし','S','b: ref<write,usize>','store(b, usize(0));','let e = a@used; %','','z@used'),
('奥の欄、持ち主なし','S','b: ref<write,P>','store(b@j, usize(0));','let y = a@p; let e = y@j; %','','z@p'),
('数の欄','T','b: ref<write,usize>','store(b, usize(0));','let e = a@used; %','','z@used'),
('配列の要素1つ','T','b: ref<write,usize>','store(b, usize(0));',el('a'),el('z'),'e'),
('配列の範囲','T','b: span<write,usize>','if (usize(1) < len(b)) { store(element(b, usize(1)), usize(0)); } else { unit };',el('a'),'','array_span(z@data)'),
('配列の範囲、分からない添字','T','b: span<write,usize>','if (n < len(b)) { store(element(b, n), usize(0)); } else { unit };',el('a'),'','array_span(z@data)'),
('奥の持ち主の欄','T2','b: ref<write,usize>','store(b, usize(0));','let y = a@t; let e = y@used; %','let y = z@t; %','y@used'),
('奥の持ち主の配列','T2','b: span<write,usize>','if (usize(1) < len(b)) { store(element(b, usize(1)), usize(0)); } else { unit };','let y = a@t; '+el('y'),'let y = z@t; %','array_span(y@data)'),
('同じ持ち主を書ける ref で数の欄','T','b: ref<write,T>','store(b@used, usize(0));','let e = a@used; %','','z'),
('同じ持ち主を書ける ref で配列を入れ替える','T','b: ref<write,T>','match try_heap_array<usize>(usize(4)) { None => { unit }, Some(hb) => { release_heap(replace(b@data, hb)); unit }, };',el('a'),'','z'),
]
OTH=lambda a:'v' if a=='z' else a.replace('z@','v@').replace('y@','u@')
def wrap(pre,x): return pre.replace('%',x) if pre else x
FORM=['N','D1','D2','D3','D4','D5','D6']
NAME={'N':'再帰なし（今のmainとの突合せ）','D1':'書いてから読む','D2':'再帰の先で書く','D3':'呼ぶ側が読む','D4':'別の関数で書く','D5':'2つの関数の輪','D6':'2段目で初めて重なる'}
def text(it,form,kind):
    n,ty,bp,W,X,Z,act=it; w='' if kind in('無','単') else W; bt=bp.split(': ')[1]
    A=f'a: ref<read,{ty}>, {bp}'; f=lambda name,body,extra='': f'fn {name}({A}{extra}, n: usize) -> unit {{ {body} }}\n'
    probe=lambda mid:wrap(X,f'if (read(e) != usize(0)) {{ {mid} let q = usize(9) / read(e); unit }} else {{ unit }}')+' '
    end='if (n == usize(0)) { unit } else { f(a, b, n - usize(1)) }'; g=''
    if form=='N': g=f('f',probe(w)+'; unit' if not X.endswith('};') else probe(w)+' unit')
    fix=lambda s:s if s.rstrip().endswith(';') else s.rstrip()+';'
    if form in('N','D1'): g=f('f',fix(probe(w))+(' unit' if form=='N' else ' '+end))
    if form=='D2': g=f('f',f'if (n == usize(0)) {{ {w} unit }} else {{ {fix(probe("f(a, b, n - usize(1));"))} unit }}')
    if form=='D3': g=f('f',f'if (n == usize(0)) {{ {w} unit }} else {{ f(a, b, n - usize(1)) }}')
    if form=='D4': g=f'fn put(b: {bt}, n: usize) -> unit {{ {w} unit }}\n'+f('f',fix(probe('put(b, n);'))+' '+end)
    if form=='D5': g=f('g',f'if (n == usize(0)) {{ {w} unit }} else {{ f(a, b, n - usize(1)) }}')+f('f',f'if (n == usize(0)) {{ unit }} else {{ {fix(probe("g(a, b, n - usize(1));"))} unit }}')
    if form=='D6': g=f('f',f'{fix(probe(w))} if (n == usize(0)) {{ unit }} else {{ f(a, c, c, n - usize(1)) }}',f', c: {bt}')
    mk,un=(x.replace('#','r') for x in MK[ty]); mo,uo=(x.replace('#','o') for x in MK[ty])
    two=kind=='別' or form=='D6'
    call=lambda b:f'f(z, {b}{", "+b2 if form=="D6" else ""}, usize(3))'
    # D6 では、初めは b だけ別の物。c が重なる
    if form=='D6': b1,b2=OTH(act).replace('e','ev') if act=='e' else OTH(act),act if kind!='別' else None
    else: b1,b2=(OTH(act) if act!='e' else 'ev') if two else act,None
    if form=='D6' and kind=='別': b2=b1
    c=call(b1)
    if form=='D3':
        c=wrap(X.replace('a@','z@'),f'if (read(e) != usize(0)) {{ {c}; let q = usize(9) / read(e); unit }} else {{ unit }}') if act!='e' or kind=='別' else wrap(Z,f'if (read(e) != usize(0)) {{ {c}; let q = usize(9) / read(e); unit }} else {{ unit }}')
        if not c.startswith(('let y','let s','let e')): pass
        if act.startswith(('y@','array_span(y')) : pass
    elif Z and not(kind=='別' and form!='D6'): c=wrap(Z,c)
    if two and Z: c=wrap(Z.replace('z@','v@').replace('let y','let u').replace('y@','u@').replace('let s','let sv').replace('len(s)','len(sv)').replace('element(s','element(sv').replace('let e','let ev'),c)
    c=fix(c)+' unit'
    if kind=='単':
        g=g.replace(f', {bp}','').replace('(a, b, ','(a, '); c=c.replace(f'f(z, {b1}, ','f(z, ')
    body=f'{mk} loan_write(r) {{ |z| {c} }};{un}'
    if two: body=f'{mk} {mo} loan_write(r) {{ |z| loan_write(o) {{ |v| {c} }} }};{uo}{un}'
    return D+g+f'fn main() -> unit {{ {body} unit }}\n'
# ptr を中に持つ struct。a だけを読取り専用で渡しても、中の ptr を通して書ける。「署名から書かない」は成り立たない
def pt(form,kind):
    w='let q0 = a@p; let y0 = a@d; let k = ref_from_ptr(write, q0, y0); store(k@payload, usize(0));' if kind!='無' else ''
    A='a: ref<read,L>, n: usize'; pr=lambda m:f'let p0 = a@p; let d0 = a@d; let e = ref_from_ptr(read, p0, d0); if (read(e@payload) != usize(0)) {{ {m} let e2 = ref_from_ptr(read, p0, d0); let q = usize(9) / read(e2@payload); unit }} else {{ unit }};'
    g={'N':f'fn f({A}) -> unit {{ {pr(w)} unit }}\n','D1':f'fn f({A}) -> unit {{ {pr(w)} if (n == usize(0)) {{ unit }} else {{ f(a, n - usize(1)) }} }}\n','D2':f'fn f({A}) -> unit {{ if (n == usize(0)) {{ {w} unit }} else {{ {pr("f(a, n - usize(1));")} unit }} }}\n','D3':f'fn f({A}) -> unit {{ if (n == usize(0)) {{ {w} unit }} else {{ f(a, n - usize(1)) }} }}\n','N3':f'fn f({A}) -> unit {{ {w} unit }}\n'}[form]
    c='loan_read(l) { |a| '+('f(a, usize(3))' if form not in('D3','N3') else pr('f(a, usize(3));')+' unit')+' };'
    return D+'struct L { p: ptr<Node>, a: Allocation, d: LifetimeDomain }\n'+g+'fn main() -> unit { match try_allocate_one<Node>() { None => { unit }, Some(w1) => { let OneBacking { allocation: al, raw } = w1; let s = into_slot<Node>(raw); let d1 = lifetime_domain(); let p1 = loan_read(d1) { |x| initialize(s, Node { next: Option<ptr<Node>>::None, payload: usize(7) }, x) }; let l = L { p: p1, a: al, d: d1 }; '+c+' let L { p, a, d } = l; let k = loan_exclusive_read(d) { |x| destroy(p, x) }; let f1 = erase_slot<Node>(k); finalize_domain(d); deallocate(a, f1); unit }, } }\n'
def cases():
    for it in L:
        for f in FORM:
            for k in('悪','無','別','単'):
              if not(k=='単' and f in('D4','D6')): yield it[0],f,k,text(it,f,k)
    for f in('N','N3','D1','D2','D3'):
        for k in('悪','無'): yield '中の ptr の先',f,k,pt(f,k)
def run(k,t):
    with tempfile.NamedTemporaryFile('w',suffix='.nl') as h:
        h.write(t); h.flush(); q=subprocess.run([k,'--check',h.name],capture_output=True,text=True,timeout=100)
    if not q.returncode: return '受理',''
    m=re.search(r'\[([\w-]+)\](.*)',q.stderr); return (m[1],q.stderr.split('\n')[0][-150:]) if m else ('?','')
if __name__=='__main__':
    J=list(cases())
    with ThreadPoolExecutor(4) as ex: R=list(ex.map(lambda j:run(sys.argv[1],j[3]),J))
    bad=0; c=collections.Counter(); T={}
    for (n,f,k,t),(r,m) in zip(J,R):
        c[k,'受理' if r=='受理' else '断る']+=1; T.setdefault((n,f),{})[k]=r
        if k=='悪' and r=='受理': bad+=1; print('!!! 誤受理',n,f); open('/tmp/readref-bad.nl','w').write(t)
        if '-v' in sys.argv and k in('無','単') and r not in('受理','P11-RECURSIVE-ANALYSIS-PRECISION'): print('  断る',k,n,f,m[-110:])
    if '-t' in sys.argv:
        for (n,f),v in T.items(): print(n,f,v)
    print(len(J),'本、誤受理',bad,dict(c))
