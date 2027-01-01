"""元が1人の時と、重ねた選択（§18.1e、PR 2680）。deep.py NEWLANGC... 良は値も見る（p=0、p=1 の順）。"""
import sys,os
T=sys.argv[1:]; HERE=os.path.dirname(os.path.abspath(__file__))
SRC=open(HERE+'/forms.py').read().split("bad=0\nfor t,S")[0]; sys.argv=['x',T[0]]; exec(SRC)
def one(j,A,B,after):
    t='let t = if (p) { T::X } else { T::Y }; ' if j=='match' else ''; pre=PRE
    if j in('fn','return'):
        pre+='fn ch(a: O, p: bool) -> O { '+(join('if',A,B) if j=='fn' else f'if (p) {{ return {{ {A} }}; }} else {{ unit }}; {B}')+' }\n'; sel='ch(a, p)'
    else: sel=join(j,A,B)
    return pre+'export(c) fn go(p: bool) -> u8 { match try_allocate_one<Node>() { None => { u8(0) }, Some(g1) => { let a0 = mk(g1, u8(1)); let O { at: oa, mem: om, life: ol } = a0; let old = oa; let a = O { at: oa, mem: om, life: ol }; '+t+f'let k = {sel}; {after} }}, }} }}\n'
RM=AGAIN+'O { at: n, mem: mem, life: life }'
OLD=CO+'let v = loan_read(life) { |s| let r = ref_from_ptr(read, old, s); read(r@v) }; '+END+'v'
OLDW=CO+'loan_read(life) { |s| let w = ref_from_ptr(write, old, s); store(w@v, u8(9)) }; let v = '+RD+'; '+END+'v'
RNG=lambda n:CO+f'let v = {RD}; let u = v + u8({n}); '+END+'u'
Q=[]
for j in J:
    Q+=[(f'1人 変える、前の ptr で読む/{j}','良','1 5',one(j,SET%'5'+PUT,'a',OLD)),
    (f'1人 変える、前の ptr で書く/{j}','良','9 9',one(j,SET%'5'+PUT,'a',OLDW)),
    (f'1人 片方だけ作り直す/{j}','良','1 7',one(j,RM,'a','fin(k)')),
    (f'1人 片方だけ作り直し、前の ptr で読む/{j}','悪','',one(j,RM,'a',OLD)),
    (f'1人 両方作り直し、前の ptr で読む/{j}','悪','',one(j,RM,RM,OLD)),
    (f'1人 片方だけ変え、前の範囲に頼る/{j}','悪','',one(j,SET%'5'+PUT,'a',RNG(254))),
    (f'1人 片方だけ変え、全部の範囲/{j}','良','251 255',one(j,SET%'5'+PUT,'a',RNG(250))),
    (f'1人 自分を指すlinkを付けて片方だけ作り直し、linkをたどる/{j}','悪','',one(j,OPEN+'loan_read(life) { |s| let w = ref_from_ptr(write, at, s); store(w@next, Option<ptr<Node>>::Some(at)) }; let e = loan_exclusive_read(life) { |z| destroy(at, z) }; let n = loan_read(life) { |s| initialize(e, Node { next: Option<ptr<Node>>::Some(at), v: u8(7) }, s) }; O { at: n, mem: mem, life: life }','a',CO+'let v = loan_read(life) { |s| let r = ref_from_ptr(read, at, s); match read(r@next) { None => { u8(0) }, Some(q) => { let z = ref_from_ptr(read, q, s); read(z@v) }, } }; '+END+'v')),
    (f'1人 自分を指すlink、作り直さない/{j}','良','0 1',one(j,OPEN+'loan_read(life) { |s| let w = ref_from_ptr(write, at, s); store(w@next, Option<ptr<Node>>::Some(at)) }; '+PUT,'a',CO+'let v = loan_read(life) { |s| let r = ref_from_ptr(read, at, s); match read(r@next) { None => { u8(0) }, Some(q) => { let z = ref_from_ptr(read, q, s); read(z@v) }, } }; '+END+'v'))]
    # 選んだ後で、もう一度変える・作り直す・選ぶ
    K=lambda s:s.replace('= a;','= k;')
    PO=lambda n:CO+f'loan_read(life) {{ |s| let w = ref_from_ptr(write, at, s); store(w@v, u8({n})) }}; let v = {RD}; let u = v + u8(250); '+END+'u'
    Q+=[(f'選んだ後に書いて、新しい値に頼る/{j}','良','255 255',prog(j,ARMS['変える'],ELSE,PO(5))),
    (f'選んだ後に書いて、前の範囲に頼る/{j}','悪','',prog(j,ARMS['そのまま'],ELSE,PO(200))),
    (f'選んだ後の ptr で、作り直した後に読む/{j}','悪','',prog(j,ARMS['作り直す'],ELSE,K(OPEN)+'let keep = at; let e = loan_exclusive_read(life) { |z| destroy(at, z) }; let n = loan_read(life) { |s| initialize(e, Node { next: Option<ptr<Node>>::None, v: u8(7) }, s) }; let at2 = n; let v = loan_read(life) { |s| let r = ref_from_ptr(read, keep, s); read(r@v) }; let e2 = loan_exclusive_read(life) { |z| destroy(at2, z) }; let r = erase_slot<Node>(e2); finalize_domain(life); deallocate(mem, r); v')),
    (f'選んだ後に、もう一度選んで終える/{j}','良','2 5',prog(j,ARMS['変える'],ELSE,'match try_allocate_one<Node>() { None => { fin(k) }, Some(g3) => { let c = mk(g3, u8(4)); let m = if (p) { let x = fin(c); k } else { let x = fin(c); k }; fin(m) }, }')),
    (f'2回選び、1回目の人を後で終える/{j}','悪','',prog(j,ARMS['変える'],ELSE,'match try_allocate_one<Node>() { None => { fin(k) }, Some(g3) => { let c = mk(g3, u8(4)); let m = if (p) { let x = fin(c); k } else { let x = fin(k); c }; let y = fin(m); fin(k) }, }')),
    (f'2回選ぶ/{j}','良','4 5',prog(j,ARMS['変える'],ELSE,'match try_allocate_one<Node>() { None => { fin(k) }, Some(g3) => { let c = mk(g3, u8(4)); let m = if (p) { let x = fin(c); k } else { let x = fin(k); c }; fin(m) }, }'))]
LATER={'OWNER-SELECT-DEFERRED','RESULT-MATCH-CONTINUATION','P13-JOIN-PRECISION','P6-JOIN-PRECISION','ALLOCATED-ORIGIN-JOIN-PRECISION','P14-LOOP-CARRY','P8-SIGNATURE-PRECISION'}
for N in T:
    c={}
    for n,ok,w,s in Q:
        o=ask(n,s,ok=='良')
        k=('良 通り値も正しい' if o[0]==o[1]=='通る' and ' '.join(o[2].split()[:2])==w else '良 ★値が違う '+str(o[2:]) if o[0]==o[1]=='通る' else '良 断る '+'/'.join(o)) if ok=='良' else '悪 ★誤受理' if '通る' in o[:2] else '悪 まだ扱わない '+o[0] if o[0] in LATER or o[0].startswith('CUSTODY') else '悪 断る '+o[0]
        c.setdefault(k,[]).append(n)
    print('#',N)
    for k in sorted(c): print(f'- {k}：{len(c[k])}　'+'、'.join(c[k]))
