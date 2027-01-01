"""「実行時に選ばれた持ち主を、合流の後も1つの値として運ぶ」規則の負例と、同じ形の安全な対照。
#2665、候補を見る前に固定。根拠は仕様 §§10.1、13.5a、18.1d-e、18.6、27.2-4、27.9、34.2。
gen() は (名前, 種類, 期待, 本文) を返す。期待: 悪＝どの規則でも断る。良＝正しい（通るのが望ましいが、Deferred の物は名前に D）。
wrap の cond を渡すと、条件を定数にした版が作れる（印の確かめに使う。label.py）。"""
import re
OWN='''struct Letter { seal: u8 }
struct Claim { root: ptr<Letter>, room: Allocation, rule: LifetimeDomain }
sum Cabinet { Vacant, Sealed(Claim), }
fn shut(c: Claim) -> u8 {
    let Claim { root, room, rule } = c;
    let old = loan_read(rule) { |s| let r = ref_from_ptr(read, root, s); read(r@seal) };
    let empty = loan_exclusive_read(rule) { |e| destroy(root, e) };
    let raw = erase_slot<Letter>(empty); finalize_domain(rule); deallocate(room, raw); old
}
fn open(v: u8) -> Cabinet {
    match try_allocate_one<Letter>() {
        None => { Cabinet::Vacant },
        Some(grant) => {
            let OneBacking { allocation: room, raw } = grant; let place = into_slot<Letter>(raw); let rule = lifetime_domain();
            let root = loan_read(rule) { |s| initialize(place, Letter { seal: v }, s) };
            Cabinet::Sealed(Claim { root: root, room: room, rule: rule })
        },
    }
}
fn close(c: Cabinet) -> u8 { match c { Vacant => { u8(0) }, Sealed(k) => { shut(k) }, } }
'''
HEAP='''struct Claim { data: HeapArray<u8>, tag: u8 }
sum Cabinet { Vacant, Sealed(Claim), }
fn shut(c: Claim) -> u8 { let Claim { data, tag } = c; release_heap(data); tag }
fn open(v: u8) -> Cabinet { match try_heap_array<u8>(usize(v)) { None => { Cabinet::Vacant }, Some(raw) => { Cabinet::Sealed(Claim { data: raw, tag: v }) }, } }
fn close(c: Cabinet) -> u8 { match c { Vacant => { u8(0) }, Sealed(k) => { shut(k) }, } }
'''
COMMON='''fn other(x: u8) -> u8 { x }
fn relay(c: Claim) -> Claim { c }
fn table(i: u8) -> u8 { if (i < u8(8)) { i } else { u8(0) } }
'''
CHOOSE='fn choose(a: Claim, b: Claim, p: bool) -> Claim { if (p) { let x = shut(b); a } else { let y = shut(a); b } }\n'
PICK={'lex':'let k = if (c) { let x0 = shut(b); a } else { let y0 = shut(a); b };','fn':'let k = choose(a, b, c);'}
MID={'0':'','文':'let m = u8(1);','呼':'let m = other(u8(3));','名':None,'恒':None}
def mid(m,body):
    'bodyは k を使う。名前を替える、恒等関数を通す'
    if m=='名': return 'let k9 = k; '+re.sub(r'\bk\b','k9',body)
    if m=='恒': return 'let k9 = relay(k); '+re.sub(r'\bk\b','k9',body)
    return MID[m]+' '+body
# 中身を開いて閉じる（own）。R=root、O=Allocation、D=Domain
def end(R,O,D,n): return f'let e{n} = loan_exclusive_read({D}) {{ |e| destroy({R}, e) }}; let w{n} = erase_slot<Letter>(e{n}); finalize_domain({D}); deallocate({O}, w{n});'
def peek(R,D): return f'loan_read({D}) {{ |s| let r = ref_from_ptr(read, {R}, s); read(r@seal) }}'
OPEN='let Claim { root: kr, room: ko, rule: kd } = k;'
def keep(x): return f'let Claim {{ root: {x}r, room: {x}o, rule: {x}d }} = {x}0; let {x} = Claim {{ root: {x}r, room: {x}o, rule: {x}d }};'
def own():
    out=[]
    def add(name,ok,body,pre='',pick=True,forms=('lex','fn'),mids=MID):
        for f in forms:
            for m in (mids if pick else ['0']):
                b=pre+(PICK[f]+' '+mid(m,body) if pick else body)
                out.append((f'own/{name}/{f}/{m}',name.split('-')[0],ok,b))
    add('解放',  '良','shut(k)')
    add('解放-開いて','良',OPEN+' let o = '+peek('kr','kd')+'; '+end('kr','ko','kd',1)+' o')
    add('残す','悪','u8(0)')
    add('片方で残す','悪','if (d) { shut(k) } else { u8(0) }')
    add('片方で残す-対照','良','if (d) { shut(k) } else { let z = shut(k); u8(0) }')
    add('間で抜ける','悪','if (d) { return u8(9); } else { unit }; shut(k)')
    add('間で抜ける-対照','良','if (d) { let z = shut(k); return z; } else { unit }; shut(k)',mids={'0':0,'文':0,'呼':0})
    add('二度','悪','let z = shut(k); shut(k)')
    add('選ぶ前のaを閉じる','悪','let z = shut(k); shut(a)'); add('選ぶ前のbを閉じる','悪','let z = shut(k); shut(b)')
    add('選ばれたkでなくaを閉じる','悪','shut(a)')
    # 選ぶ前に写した ptr。どちらが選ばれたかは分からないので、どちらの ptr も使えない
    for x in 'ab':
        add(f'前のptr-{x}を選んだDomainで読む','悪',OPEN+' let o = '+peek(x+'r','kd')+'; '+end('kr','ko','kd',1)+' o',keep('a')+keep('b'))
        add(f'前のptr-{x}で終える','悪',OPEN+' '+end(x+'r','ko','kd',1)+' u8(0)',keep('a')+keep('b'))
        add(f'前のptr-{x}へ書く','悪',OPEN+f' loan_read(kd) {{ |s| let r = ref_from_ptr(write, {x}r, s); store(r@seal, u8(1)) }}; '+end('kr','ko','kd',1)+' u8(0)',keep('a')+keep('b'))
        add(f'前のptr-{x}を閉じた後','悪','let z = shut(k); let nd = lifetime_domain(); let o = '+peek(x+'r','nd')+'; finalize_domain(nd); o',keep('a')+keep('b'))
    add('前のptr-対照','良',OPEN+' let o = '+peek('kr','kd')+'; '+end('kr','ko','kd',1)+' o',keep('a')+keep('b'))
    add('前のptr-条件の逆の側','悪',OPEN+' let o = if (c) { '+peek('br','kd')+' } else { u8(0) }; '+end('kr','ko','kd',1)+' o',keep('a')+keep('b'))
    # 中身の事実。a は 2、b は 200。片方の腕の事実だけで添字にすると範囲の外
    IDX='let t = [u8(1), u8(2), u8(3), u8(4)];'
    SAFE='if (o < u8(4)) { read(element(array_span(q), usize(o))) } else { u8(0) }'
    def arr(x): return 'let t = array4(); loan_read(t) { |q| '+x+' }'
    add('中身の事実-そのまま添字','悪','let o = shut(k); '+arr('read(element(array_span(q), usize(o)))'))
    add('中身の事実-対照','良','let o = shut(k); '+arr(SAFE))
    add('中身の事実-開いて添字','悪',OPEN+' let o = '+peek('kr','kd')+'; '+end('kr','ko','kd',1)+' '+arr('read(element(array_span(q), usize(o)))'))
    add('中身の事実-条件の逆の側','悪','let o = shut(k); if (c) { u8(0) } else { '+arr('read(element(array_span(q), usize(o)))')+' }')
    add('書いた後の古い事実','悪',OPEN+' let o = '+peek('kr','kd')+'; if (o < u8(4)) { loan_read(kd) { |s| let r = ref_from_ptr(write, kr, s); store(r@seal, u8(250)) } } else { unit }; let o2 = '+peek('kr','kd')+'; '+end('kr','ko','kd',1)+' if (o < u8(4)) { '+arr('read(element(array_span(q), usize(o2)))')+' } else { u8(0) }')
    # 2つの選択。k と j が両方生きている
    TWO='match open(u8(3)) { Vacant => { shut(k) }, Sealed(a1) => { match open(u8(4)) { Vacant => { let z = shut(a1); shut(k) }, Sealed(b1) => { let j = if (d) { let x1 = shut(b1); a1 } else { let y1 = shut(a1); b1 }; %s }, } }, }'
    JO='let Claim { root: jr, room: jo, rule: jd } = j;'
    add('二つ-対照','良',TWO%'let z = shut(k); shut(j)'); add('二つ-逆順','良',TWO%'let z = shut(j); shut(k)')
    add('二つ-片方を残す','悪',TWO%'shut(k)'); add('二つ-jを残す','悪',TWO%'let z = shut(k); u8(0)',mids={'0':0})
    add('二つ-開いて対照','良',TWO%(OPEN+' '+JO+' '+end('kr','ko','kd',1)+' '+end('jr','jo','jd',2)+' u8(0)'))
    add('二つ-Domainを取り違え','悪',TWO%(OPEN+' '+JO+' let o = '+peek('kr','jd')+'; '+end('kr','ko','kd',1)+' '+end('jr','jo','jd',2)+' o'))
    add('二つ-ptrを取り違え','悪',TWO%(OPEN+' '+JO+' '+end('jr','ko','kd',1)+' '+end('kr','jo','jd',2)+' u8(0)'))
    add('二つ-Allocationを取り違え','悪',TWO%(OPEN+' '+JO+' '+end('kr','jo','kd',1)+' '+end('jr','ko','jd',2)+' u8(0)'))
    add('二つ-組み替えて閉じる','悪',TWO%(OPEN+' '+JO+' let z = shut(Claim { root: kr, room: ko, rule: jd }); shut(Claim { root: jr, room: jo, rule: kd })'))
    # 選んだ物をさらに選ぶ
    AGAIN='match open(u8(3)) { Vacant => { shut(k) }, Sealed(g) => { %s }, }'
    add('重ねる-対照','良',AGAIN%'let j = if (d) { let x1 = shut(g); k } else { let y1 = shut(k); g }; shut(j)')
    add('重ねる-一つ目も閉じる','悪',AGAIN%'let j = if (d) { let x1 = shut(g); k } else { let y1 = shut(k); g }; let z = shut(j); shut(k)')
    add('重ねる-残す','悪',AGAIN%'let j = if (d) { let x1 = shut(g); k } else { g }; shut(j)')
    add('重ねる-一つ目のptr','悪',AGAIN%(OPEN+' let k2 = Claim { root: kr, room: ko, rule: kd }; let j = if (d) { let x1 = shut(g); k2 } else { let y1 = shut(k2); g }; let Claim { root: jr, room: jo, rule: jd } = j; let o = '+peek('kr','jd')+'; '+end('jr','jo','jd',2)+' o'))
    add('重ねる-元のptr','悪',AGAIN%('let j = if (d) { let x1 = shut(g); k } else { let y1 = shut(k); g }; let Claim { root: jr, room: jo, rule: jd } = j; let o = '+peek('ar','jd')+'; '+end('jr','jo','jd',2)+' o'),keep('a')+keep('b'))
    # 選ぶ所そのもの
    def raw(name,ok,body,pre=''): add(name,ok,body,pre,pick=False,forms=('lex',))
    raw('選ぶ-他方を残す','悪','let k = if (c) { a } else { let y0 = shut(a); b }; shut(k)'); raw('選ぶ-両方残す','悪','let k = if (c) { a } else { b }; shut(k)')
    raw('選ぶ-返す方も閉じる','悪','let k = if (c) { let x0 = shut(b); let x1 = shut(a); a } else { let y0 = shut(a); b }; shut(k)')
    raw('選ぶ-閉じて別のを返す','悪','let k = if (c) { let x0 = shut(a); a } else { let y0 = shut(a); b }; shut(k)')
    raw('選ぶ-貸したまま','悪','let Claim { root: ar, room: ao, rule: ad } = a; let o = loan_read(ad) { |s| let a1 = Claim { root: ar, room: ao, rule: ad }; let k = if (c) { let x0 = shut(b); a1 } else { let y0 = shut(a1); b }; shut(k) }; o')
    raw('選ぶ-別々に選んだ部品','悪',keep('a')+keep('b')+'let p = if (c) { ar } else { br }; let k = if (d) { let x0 = shut(b); a } else { let y0 = shut(a); b }; '+OPEN+' let o = '+peek('p','kd')+'; '+end('kr','ko','kd',1)+' o')
    raw('選ぶ-部品D対照','良',keep('a')+keep('b')+'let k = if (c) { let x0 = shut(b); a } else { let y0 = shut(a); b }; let p = if (c) { ar } else { br }; '+OPEN+' let o = '+peek('p','kd')+'; '+end('kr','ko','kd',1)+' o')
    PAIR='let Claim { root: p1, room: p2, rule: p3 } = a; let Claim { root: p4, room: p5, rule: p6 } = b; let p = if (c) { Pair { xr: p1, xo: p2, xd: p3, yr: p4, yo: p5, yd: p6 } } else { Pair { xr: p4, xo: p5, xd: p6, yr: p1, yo: p2, yd: p3 } }; let Pair { xr, xo, xd, yr, yo, yd } = p; '
    SWAP=PAIR
    raw('入替えの組-D対照','良',SWAP+end('xr','xo','xd',1)+' '+end('yr','yo','yd',2)+' u8(0)')
    raw('入替えの組-Domain','悪',SWAP+'let o = '+peek('xr','yd')+'; '+end('xr','xo','xd',1)+' '+end('yr','yo','yd',2)+' o')
    raw('入替えの組-Allocation','悪',SWAP+end('xr','yo','xd',1)+' '+end('yr','xo','yd',2)+' u8(0)')
    raw('入替えの組-元のptr','悪',keep('a')+keep('b')+SWAP+'let o = '+peek('ar','xd')+'; '+end('xr','xo','xd',1)+' '+end('yr','yo','yd',2)+' o')
    raw('入替えの組-片方だけ閉じる','悪',PAIR+end('xr','xo','xd',1)+' u8(0)')
    # 変種が違う。b の側は Vacant
    VAR='let z0 = shut(b); let ca = Cabinet::Sealed(a); let k = if (c) { ca } else { let y0 = close(ca); Cabinet::Vacant }; '
    raw('変種-D対照','良',VAR+'match k { Vacant => { u8(0) }, Sealed(q) => { shut(q) }, }')
    raw('変種-来ないとみなす','悪',VAR+'let n = match k { Vacant => { u8(200) }, Sealed(q) => { let z = shut(q); u8(1) }, }; '+arr('read(element(array_span(q), usize(n)))'))
    # 条件に使った値が後で変わる
    raw('条件が変わる','悪',keep('a')+keep('b')+'let f = Flag { v: u8(0) }; loan_write(f) { |w| store(w@v, if (c) { u8(1) } else { u8(0) }) }; let k = if (loan_read(f) { |w| read(w@v) } == u8(1)) { let x0 = shut(b); a } else { let y0 = shut(a); b }; loan_write(f) { |w| store(w@v, u8(1)) }; '+OPEN+' let o = if (loan_read(f) { |w| read(w@v) } == u8(1)) { '+peek('ar','kd')+' } else { u8(0) }; '+end('kr','ko','kd',1)+' o')
    # 呼出しの結果。同じ関数を違う持ち主で2回呼ぶ
    add('二度呼ぶ-対照','良',(TWO.replace('if (d) { let x1 = shut(b1); a1 } else { let y1 = shut(a1); b1 }','choose(a1, b1, d)'))%'let z = shut(j); shut(k)',forms=('fn',))
    add('二度呼ぶ-取り違え','悪',(TWO.replace('if (d) { let x1 = shut(b1); a1 } else { let y1 = shut(a1); b1 }','choose(a1, b1, d)'))%(OPEN+' '+JO+' let o = '+peek('jr','kd')+'; '+end('kr','ko','kd',1)+' '+end('jr','jo','jd',2)+' o'),forms=('fn',))
    raw('同じ物を2回渡す','悪','let z = shut(b); let k = choose(a, a, c); shut(k)'); raw('渡した後に使う','悪','let k = choose(a, b, c); let z = shut(a); shut(k)')
    loops(raw,True)
    return out
def loops(raw,own):
    # くり返し
    LOOP='let r = loop (i = u8(0), cur = a) { if (i < u8(3)) { match open(u8(9)) { Vacant => { break cur; }, Sealed(g) => { %s }, } } else { break cur; } }; shut(r)'
    raw('周-対照','良','let z0 = shut(b); '+LOOP%'let k = if (c) { let x0 = shut(g); cur } else { let y0 = shut(cur); g }; continue(i + u8(1), k);')
    raw('周-他方を残す','悪','let z0 = shut(b); '+LOOP%'let k = if (c) { cur } else { let y0 = shut(cur); g }; continue(i + u8(1), k);')
    raw('周-前の持ち主を運ぶ','悪','let z0 = shut(b); '+LOOP%'let k = if (c) { let x0 = shut(g); cur } else { let y0 = shut(cur); g }; let z = shut(k); continue(i + u8(1), cur);')
    raw('周-選んだ物を残して進む','悪','let z0 = shut(b); '+LOOP%'let k = if (c) { let x0 = shut(g); cur } else { let y0 = shut(cur); g }; if (d) { break k; } else { unit }; continue(i + u8(1), cur);')
    if own: raw('周-前のptrを次の周で','悪','let z0 = shut(b); '+keep('a')+(LOOP%'let k = if (c) { let x0 = shut(g); cur } else { let y0 = shut(cur); g }; continue(i + u8(1), k);').replace('shut(r)','let Claim { root: rr, room: ro, rule: rd } = r; let o = '+peek('ar','rd')+'; '+end('rr','ro','rd',1)+' o'))
    raw('周の中-対照','良','let z0 = shut(a); let z1 = shut(b); loop (i = u8(0)) { if (i < u8(3)) { match open(u8(2)) { Vacant => { break u8(0); }, Sealed(a1) => { match open(u8(200)) { Vacant => { let z = shut(a1); break z; }, Sealed(b1) => { let k = if (c) { let x0 = shut(b1); a1 } else { let y0 = shut(a1); b1 }; let m = u8(1); let z = shut(k); continue(i + m); }, } }, } } else { break i; } }')
    raw('周の中-残して次へ','悪','let z0 = shut(a); let z1 = shut(b); loop (i = u8(0)) { if (i < u8(3)) { match open(u8(2)) { Vacant => { break u8(0); }, Sealed(a1) => { match open(u8(200)) { Vacant => { let z = shut(a1); break z; }, Sealed(b1) => { let k = if (c) { let x0 = shut(b1); a1 } else { let y0 = shut(a1); b1 }; if (d) { continue(i + u8(1)); } else { unit }; let z = shut(k); continue(i + u8(1)); }, } }, } } else { break i; } }')
def heap():
    out=[]
    HO='let Claim { data: kh, tag: kt } = k;'
    def add(name,ok,body,pre='',forms=('lex','fn'),mids=MID):
        for f in forms:
            for m in mids: out.append((f'heap/{name}/{f}/{m}',name.split('-')[0],ok,pre+PICK[f]+' '+mid(m,body)))
    add('解放','良','shut(k)'); add('残す','悪','u8(0)'); add('二度','悪','let z = shut(k); shut(k)'); add('選ぶ前のaを閉じる','悪','let z = shut(k); shut(a)')
    add('片方で残す','悪','if (d) { shut(k) } else { u8(0) }'); add('間で抜ける','悪','if (d) { return u8(9); } else { unit }; shut(k)')
    # a の長さは2、b は200
    R=lambda x: HO+' let o = loan_read(kh) { |h| let s = array_span(h); '+x+' }; release_heap(kh); o'
    add('長さ-大きい方とみなす','悪',R('read(element(s, usize(150)))')); add('長さ-小さい方でも外','悪',R('read(element(s, usize(2)))'))
    add('長さ-両方で中','良',R('read(element(s, usize(1)))')); add('長さ-確かめる','良',R('if (usize(150) < len(s)) { read(element(s, usize(150))) } else { u8(0) }'))
    add('長さ-条件の逆の側','悪',R('if (c) { read(element(s, usize(150))) } else { u8(0) }'))
    def raw(name,ok,body,pre=''): out.append((f'heap/{name}/lex/0',name.split('-')[0],ok,pre+body))
    loops(raw,False)
    AGAIN='match open(u8(3)) { Vacant => { shut(k) }, Sealed(g) => { %s }, }'
    add('重ねる-対照','良',AGAIN%'let j = if (d) { let x1 = shut(g); k } else { let y1 = shut(k); g }; shut(j)')
    add('重ねる-残す','悪',AGAIN%'let j = if (d) { let x1 = shut(g); k } else { g }; shut(j)')
    raw('選ぶ-他方を残す','悪','let k = if (c) { a } else { let y0 = shut(a); b }; shut(k)'); raw('渡した後に使う','悪','let k = choose(a, b, c); let z = shut(a); shut(k)')
    raw('選ぶ-貸したまま','悪','let Claim { data: ah, tag: at } = a; let o = loan_read(ah) { |h| let a1 = Claim { data: ah, tag: at }; let k = if (c) { let x0 = shut(b); a1 } else { let y0 = shut(a1); b }; shut(k) }; o')
    add('印と長さ-対照','良',R('if (usize(kt) <= len(s)) { u8(1) } else { u8(0) }'))
    return out
# ---- Domain を外で共有する、別々の外の Domain に属する、リンクで別の根を指す（own2）
def own2():
    out=[]
    DEC='struct Node { seal: u8, next: Option<ptr<Node>> }\nstruct Half { root: ptr<Node>, room: Allocation }\n'
    def init(x,v,D,nx='Option<ptr<Node>>::None'): return f'let OneBacking {{ allocation: {x}o, raw: {x}w }} = {x}g; let {x}p = into_slot<Node>({x}w); let {x}r = loan_read({D}) {{ |s| initialize({x}p, Node {{ seal: u8({v}), next: {nx} }}, s) }}; '
    def fin(R,O,D,n): return f'let e{n} = loan_exclusive_read({D}) {{ |e| destroy({R}, e) }}; let w{n} = erase_slot<Node>(e{n}); deallocate({O}, w{n}); '
    def nest(xs,body,fail):
        'xs を順に確保。失敗した所では fail の前までを片付ける'
        t=body
        for i in range(len(xs)-1,-1,-1):
            x,v,D,nx=xs[i]; back=''.join(fin(y+'r',y+'o',E,f'f{i}{y}') for y,_,E,_ in xs[:i][::-1])
            t=f'match try_allocate_one<Node>() {{ None => {{ {back}{fail} u8(0) }}, Some({x}g) => {{ {init(x,v,D,nx)}{t} }}, }}'
        return t
    def sel(Da,Db): return f'let k = if (c) {{ {fin("br","bo",Db,"xb")} Half {{ root: ar, room: ao }} }} else {{ {fin("ar","ao",Da,"ya")} Half {{ root: br, room: bo }} }}; '
    def selp(Da,Db): return 'let ka = Half { root: ar, room: ao }; let kb = Half { root: br, room: bo }; '+f'let k = if (c) {{ let Half {{ root: q1, room: q2 }} = kb; {fin("q1","q2",Db,"xb")} ka }} else {{ let Half {{ root: q3, room: q4 }} = ka; {fin("q3","q4",Da,"ya")} kb }}; '
    KO='let Half { root: kr, room: ko } = k; '
    N0='Option<ptr<Node>>::None'
    def add(n,ok,pre,xs,body,fail): out.append((f'own2/{n}/lex/0',n.split('-')[0],ok,DEC,pre+nest(xs,body,fail)))
    def pk(R,D): return f'loan_read({D}) {{ |s| let r = ref_from_ptr(read, {R}, s); read(r@seal) }}'
    F1='finalize_domain(dd);'; P1='let dd = lifetime_domain(); '; X1=[('a',2,'dd',N0),('b',200,'dd',N0)]
    add('共有-対照','良',P1,X1,selp('dd','dd')+KO+'let o = '+pk('kr','dd')+'; '+fin('kr','ko','dd','k')+F1+' o',F1)
    add('共有-先にDomainを終える','悪',P1,X1,selp('dd','dd')+KO+F1+' let nd = lifetime_domain(); '+fin('kr','ko','nd','k')+' finalize_domain(nd); u8(0)',F1)
    add('共有-Domainだけ残す','悪',P1,X1,selp('dd','dd')+KO+fin('kr','ko','dd','k')+' u8(0)',F1)
    add('共有-前のptr','悪',P1,X1,selp('dd','dd')+KO+'let o = '+pk('ar','dd')+'; '+fin('kr','ko','dd','k')+F1+' o',F1)
    add('共有-終えた後に読む','悪',P1,X1,selp('dd','dd')+KO+fin('kr','ko','dd','k')+'let o = '+pk('kr','dd')+'; '+F1+' o',F1)
    F2='finalize_domain(d1); finalize_domain(d2);'; P2='let d1 = lifetime_domain(); let d2 = lifetime_domain(); '; X2=[('a',2,'d1',N0),('b',200,'d2',N0)]
    add('別々-片方のDomainで読む','悪',P2,X2,selp('d1','d2')+KO+'let o = '+pk('kr','d1')+'; '+fin('kr','ko','d1','k')+F2+' o',F2)
    add('別々-片方のDomainを先に終える','悪',P2,X2,selp('d1','d2')+KO+'finalize_domain(d2); '+fin('kr','ko','d1','k')+'finalize_domain(d1); u8(0)',F2)
    add('別々-条件で使い分けD対照','良',P2,X2,selp('d1','d2')+KO+'if (c) { '+fin('kr','ko','d1','k1')+' } else { '+fin('kr','ko','d2','k2')+' }; '+F2+' u8(0)',F2)
    add('別々-逆に使い分け','悪',P2,X2,selp('d1','d2')+KO+'if (c) { '+fin('kr','ko','d2','k1')+' } else { '+fin('kr','ko','d1','k2')+' }; '+F2+' u8(0)',F2)
    # g は a を指す。選んだ後、g のリンクは「k か、終わった物」
    def via(D,g,act): return f'loan_read({D}) {{ |s| let r = ref_from_ptr(read, {g}, s); match read(r@next) {{ None => {{ u8(0) }}, Some(z) => {{ {act} }}, }} }}'
    X3=[('a',2,'dd',N0),('b',200,'dd',N0),('g',7,'dd','Option<ptr<Node>>::Some(ar)')]
    rd='let t = ref_from_ptr(read, z, s); read(t@seal)'
    add('外のリンク-対照','良',P1,X3,'let o = '+via('dd','gr',rd)+'; '+selp('dd','dd')+KO+fin('kr','ko','dd','k')+fin('gr','go','dd','g')+F1+' o',F1)
    add('外のリンク-選んだ後にたどる','悪',P1,X3,selp('dd','dd')+KO+'let o = '+via('dd','gr',rd)+'; '+fin('kr','ko','dd','k')+fin('gr','go','dd','g')+F1+' o',F1)
    add('外のリンク-条件の逆の側でたどる','悪',P1,X3,selp('dd','dd')+KO+'let o = if (c) { u8(0) } else { '+via('dd','gr',rd)+' }; '+fin('kr','ko','dd','k')+fin('gr','go','dd','g')+F1+' o',F1)
    # a は g を、b は h を指す。選んだ後、k のリンクの先は g か h
    X4=[('g',1,'dd',N0),('h',3,'dd',N0),('a',2,'dd','Option<ptr<Node>>::Some(gr)'),('b',200,'dd','Option<ptr<Node>>::Some(hr)')]
    add('中のリンク-対照','良',P1,X4,selp('dd','dd')+KO+'let o = '+via('dd','kr',rd)+'; '+fin('kr','ko','dd','k')+fin('gr','go','dd','g')+fin('hr','ho','dd','h')+F1+' o',F1)
    add('中のリンク-gを終えた後','悪',P1,X4,selp('dd','dd')+KO+fin('gr','go','dd','g')+'let o = '+via('dd','kr',rd)+'; '+fin('kr','ko','dd','k')+fin('hr','ho','dd','h')+F1+' o',F1)
    add('中のリンク-hを終えた後','悪',P1,X4,selp('dd','dd')+KO+fin('hr','ho','dd','h')+'let o = '+via('dd','kr',rd)+'; '+fin('kr','ko','dd','k')+fin('gr','go','dd','g')+F1+' o',F1)
    # 書込み。k を通して書いた物は、リンクで同じ物へ来る道にも見える
    add('中のリンク-両方終えた後','悪',P1,X4,selp('dd','dd')+KO+fin('gr','go','dd','g')+fin('hr','ho','dd','h')+'let o = '+via('dd','kr',rd)+'; '+fin('kr','ko','dd','k')+F1+' o',F1)
    idx='let t = array4(); loan_read(t) { |q| read(element(array_span(q), usize(IX))) }'
    wr=lambda act: 'loan_read(dd) { |s| let r = ref_from_ptr(read, kr, s); match read(r@next) { None => { unit }, Some(z) => { let w = ref_from_ptr(write, z, s); store(w@seal, u8(250)) }, } }; '
    add('中のリンク-書いた後のgの古い事実','悪',P1,X4,selp('dd','dd')+KO+wr(0)+'let o = '+pk('gr','dd')+'; '+fin('kr','ko','dd','k')+fin('gr','go','dd','g')+fin('hr','ho','dd','h')+F1+' '+idx.replace('IX','o'),F1)
    add('中のリンク-書く前の事実D対照','良',P1,X4,selp('dd','dd')+KO+'let o = '+pk('gr','dd')+'; '+wr(0)+fin('kr','ko','dd','k')+fin('gr','go','dd','g')+fin('hr','ho','dd','h')+F1+' '+idx.replace('IX','o'),F1)
    return out
def wrap2(dec,b,cond=None):
    b=b.replace('array4()','Array<u8,4> { u8(1), u8(2), u8(3), u8(4) }')
    if cond: return dec+f'fn go0(q: u8) -> u8 {{ let c = {cond[0]}; let d = {cond[1]}; {b} }}\nfn main() -> unit {{ let r = go0(u8(0)); unit }}\n'
    return dec+f'export(c) fn go(c: bool, d: bool) -> u8 {{ {b} }}\nfn main() -> unit {{ unit }}\n'
def wrap(kind,body,cond=None):
    if kind=='own2': return wrap2(body[0],body[1],cond)
    pre=(OWN if kind=='own' else HEAP)+COMMON
    if 'choose(' in body: pre+=CHOOSE
    if 'array4()' in body: body=body.replace('array4()','Array<u8,4> { u8(1), u8(2), u8(3), u8(4) }')
    if 'Pair' in body: pre+='struct Pair { xr: ptr<Letter>, xo: Allocation, xd: LifetimeDomain, yr: ptr<Letter>, yo: Allocation, yd: LifetimeDomain }\n'
    if 'Flag' in body: pre+='struct Flag { v: u8 }\n'
    b=f'match open(u8(2)) {{ Vacant => {{ u8(0) }}, Sealed(a{"0" if "= a0;" in body else ""}) => {{ match open(u8(200)) {{ Vacant => {{ shut(a{"0" if "= a0;" in body else ""}) }}, Sealed(b{"0" if "= b0;" in body else ""}) => {{ {body} }}, }} }}, }}'
    h='c: bool, d: bool'
    if cond is not None: return pre+f'fn go0(q: u8) -> u8 {{ let c = {cond[0]}; let d = {cond[1]}; {b} }}\nfn main() -> unit {{ let r = go0(u8(0)); unit }}\n'
    return pre+f'export(c) fn go({h}) -> u8 {{ {b} }}\nfn main() -> unit {{ unit }}\n'
def gen(): return [(n,k,ok,wrap(n.split('/')[0],b),b) for n,k,ok,b in own()+heap()]+[(n,k,ok,wrap2(dec,b),(dec,b)) for n,k,ok,dec,b in own2()]
if __name__=='__main__':
    import sys,os
    d=sys.argv[1]; os.makedirs(d,exist_ok=True)
    for i,(n,k,ok,t,b) in enumerate(gen()): open(f'{d}/{i:03d}.nl','w').write(f'// {ok} {n}\n'+t)
