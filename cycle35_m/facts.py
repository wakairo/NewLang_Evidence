"""持ち主と ptr が持つ事実（OWNER_FACTS.md）の行ごとに、その欄だけを変えた例を流す（#2687、第35回、M）。
使い方: CC=gcc-14 python3 facts.py NEWLANGC   良＝通るべき、悪＝断るべき。--check / Cの生成 / ASanでの値。"""
import os,sys
H_=os.path.dirname(os.path.abspath(__file__))+'/../cycle34_m/'
exec(open(H_+'loop2.py').read().split("t('良','3つを回す'")[0].replace("os.path.dirname(os.path.abspath(__file__))+'/forms.py'","H_+'forms.py'"))
miss=[]
def show(row,k,n,s):
    r=ask(N,s,True); ok=(r[0]=='通る')==(k=='良') and r[0:2].count('通る')!=1 and not(len(r)>2 and not re.fullmatch(r'[\d ]+',r[2]))
    ok=ok or k=='測'
    if not ok: miss.append((row,n,r))
    print(row,k,n,'：',' / '.join(map(str,r)),'' if ok else ' ★')
def P(row,k,n,b,pre=''): show(row,k,n,pre+F+W.replace('BODY',b))
RDQ=lambda q:f'loan_read(life) {{ |s| let r = ref_from_ptr(read, {q}, s); read(r@v) }}'
SW='continue(y, x'+I
SEL=lambda A,B:f'let k = if (p) {{ let e0 = fin(b); {A} }} else {{ let e1 = fin(a); {B} }}; '
SP='let O { at: oa, mem: om, life: ol } = a; let old = oa; let a9 = O { at: oa, mem: om, life: ol }; '
OX='let O { at, mem, life } = x; '
ga=SP+ZC
# --- ptr の持ち主
P('T1','良','取り直したptrで読む',L('let n = renew(x, u8(5)); continue(y, n'+I,post=CO+f'let v = {RDQ("at")}; '+END+'v'))
P('T1','悪','作り直しの前のptrで読む',ga+'let k = renew(a9, u8(5)); let eb = fin(b); '+CO+f'let v = {RDQ("old")}; '+END+'v')
P('T1','悪','前の周のptrを次の周で読む',SP+L(OX+f'let v = {RDQ("q")}; continue(y, '+BK+', q'+I,par='x = a9, y = b, q = old'))
P('T2','良','自分のAllocationで組む',L(OX+'continue(y, '+BK+I))
P('T2','悪','Allocationを取り替えて組む',L(OX+'let O { at: a2, mem: m2, life: l2 } = y; continue(O { at: at, mem: m2, life: life }, O { at: a2, mem: mem, life: l2 }'+I))
P('T3','悪','Domainを取り替えて組む',L(OX+'let O { at: a2, mem: m2, life: l2 } = y; continue(O { at: at, mem: mem, life: l2 }, O { at: a2, mem: m2, life: life }'+I))
T4=lambda bad:ZC+'let O { at: oa, mem: om, life: ol } = a; let O { at: ba, mem: bm, life: bl } = b; let eb = loan_exclusive_read(bl) { |z| destroy(ba, z) }; let p3 = loan_read('+('ol' if bad else 'bl')+') { |s| initialize(eb, Node { next: Option<ptr<Node>>::None, v: u8(9) }, s) }; let k = loop (x = O { at: oa, mem: om, life: ol }, i = u8(0)) { if (i < u8(2)) { continue(x, i + u8(1)); } else { break x; } }; '+('let z = fin(k); finalize_domain(bl); z' if bad else 'let z = fin(k); let y = fin(O { at: p3, mem: bm, life: bl }); z')
P('T4','良','外の根は別のDomainにある',T4(0))
P('T4','悪','外に別の根を残してDomainを終える',T4(1))
P('T5','良','選ばない方を終える',SEL('a','b')+ZC+'fin(k)')
P('T5','悪','選ばない方を忘れる','let k = if (p) { a } else { let e1 = fin(a); b }; '+ZC+'fin(k)')
P('T5','悪','同じ持ち主を2度渡す',L('let e = fin(y); continue(x, x'+I))
RNG=lambda m:CO+f'let v = {RD}; let u = v + u8({m}); '+END+'u'
P('T6','良','両方の辺で成り立つ範囲',SEL('setv(a, u8(5))','setv(b, u8(7))')+ZC+RNG(248))
P('T6','悪','片方の辺だけの範囲',SEL('setv(a, u8(5))','setv(b, u8(200))')+ZC+RNG(248))
P('T6','悪','入口だけの範囲',L('let n = setv(x, u8(200)); continue(y, n'+I,post=RNG(250)))
LINK=lambda o,t_:f'let O {{ at, mem, life }} = {o}; loan_read(life) {{ |s| let w = ref_from_ptr(write, at, s); store(w@next, Option<ptr<Node>>::Some({t_})) }}; O {{ at: at, mem: mem, life: life }}'
OC='let O { at: ca, mem: cm, life: cl } = c; let tc = ca; '
FO=CO+'let v = loan_read(life) { |s| let r = ref_from_ptr(read, at, s); match read(r@next) { None => { u8(0) }, Some(q) => { loan_read(cl) { |s2| let z = ref_from_ptr(read, q, s2); read(z@v) } }, } }; '+END
P('T7','良','linkの先が、どの辺でも生きている外の根',OC+SEL(LINK('a','tc'),LINK('b','tc'))+FO+'let ec = fin(O { at: ca, mem: cm, life: cl }); v')
P('T7','悪','linkの先を、終えた後にたどる',OC+SEL(LINK('a','tc'),LINK('b','tc'))+'let ec = fin(O { at: ca, mem: cm, life: cl }); '+CO+'let v = loan_read(life) { |s| let r = ref_from_ptr(read, at, s); match read(r@next) { None => { u8(0) }, Some(q) => { let z = ref_from_ptr(read, q, s); read(z@v) }, } }; '+END+'v')
P('T7','悪','片方の辺だけ、終えた相手を指す',OC+'let k = if (p) { let O { at: ba, mem: bm, life: bl } = b; let tb = ba; let e0 = fin(O { at: ba, mem: bm, life: bl }); '+LINK('a','tb')+' } else { let e1 = fin(a); '+LINK('b','tc')+' }; '+FO+'let ec = fin(O { at: ca, mem: cm, life: cl }); v')
LV='let small = u8(3); '
P('T8','良','writeで借りたlocalのptrで書く',ZC+'let eb = fin(b); let z = Node { next: Option<ptr<Node>>::None, v: u8(1) }; loan_write(z) { |w| store(w@v, u8(2)) }; fin(a)')
P('T8','測','readで借りて取ったptrから、writeで借り直す',ZC+SEL('a','b')+CO+'let q = loan_read(life) { |s| let r = ref_from_ptr(read, at, s); ptr_from_ref(r) }; loan_read(life) { |s| let w = ref_from_ptr(write, q, s); store(w@v, u8(9)) }; let v = '+RDQ('at')+'; '+END+'v')
P('T8','良','選んだ持ち主のptrで、読みも書きもする',ZC+SEL('a','b')+'let k2 = setv(k, u8(9)); fin(k2)')
WEAK=lambda o:'let O { at, mem, life } = '+o+'; let q = loan_read(life) { |s| let r = ref_from_ptr(read, at, s); ptr_from_ref(r) }; O { at: q, mem: mem, life: life }'
WF='fn weak(o: O) -> O { '+WEAK('o')+' }\n'
def WP(k,n,b): show('T8',k,n,F+WF+W.replace('BODY',b))
for w,f in(('直接',WEAK),('関数で',lambda o:'weak('+o+')')):
    WP('良','読むだけの権利のptrを片方の辺で渡し、読むだけ（'+w+'）',ZC+SEL(f('a'),'b')+'fin(k)')
    WP('悪','読むだけの権利のptrを片方の辺で渡し、後で書く（'+w+'）',ZC+SEL(f('a'),'b')+'let k2 = setv(k, u8(9)); fin(k2)')
    WP('悪','読むだけの権利のptrを1つのcontinueで渡し、後で書く（'+w+'）',L('if (p) { let n = '+('{ '+f('x')+' }')+'; continue(y, n'+I+' } else { continue(y, x'+I+' }',post='let k2 = setv(k, u8(9)); fin(k2)'))
    WP('悪','読むだけの権利のptrを渡し、次の周で書く（'+w+'）',L('let m = setv(x, u8(3)); let n = '+('{ '+f('m')+' }')+'; continue(y, n'+I))
    WP('良','作り直せば、権利は戻る（'+w+'）',L('let m = renew(x, u8(3)); let m2 = setv(m, u8(4)); let n = '+('{ '+f('m2')+' }')+'; continue(y, n'+I))
OW='let O { at: ca, mem: cm, life: cl } = c; let tc = ca; let tr = loan_read(cl) { |s| let r = ref_from_ptr(read, tc, s); ptr_from_ref(r) }; '
FW=CO+'let v = loan_read(life) { |s| let r = ref_from_ptr(read, at, s); match read(r@next) { None => { u8(0) }, Some(q) => { loan_read(cl) { |s2| let z = ref_from_ptr(write, q, s2); store(z@v, u8(9)); u8(1) } }, } }; '+END+'let ec = fin(O { at: ca, mem: cm, life: cl }); ec'
LP=lambda t_:ZC.replace(ZC,OW)+'let a7 = '+'{ '+LINK('a','tc')+' }; let b7 = { '+LINK('b','tc')+' }; let k = loop (x = a7, y = b7, i = u8(0)) { if (i < u8(3)) { if (p) { let n = { '+LINK('x',t_)+' }; continue(y, n, i + u8(1)); } else { continue(y, x, i + u8(1)); } } else { let e = fin(y); break x; } }; '
P('T8','良','linkの先へ書く権利が、どの辺にもある',OW+SEL(LINK('a','tc'),LINK('b','tc'))+FW)
P('T8','悪','片方の辺だけ、linkが読むだけの権利',OW+SEL(LINK('a','tr'),LINK('b','tc'))+FW)
P('T8','測','くり返しで、linkの先へ書く権利を保つ',LP('tc')+FW)
P('T8','悪','1つのcontinueだけ、linkが読むだけの権利',LP('tr')+FW)
FR='fn rd1(r: ref<read,Node>) -> u8 { read(r@v) }\nfn wr1(r: ref<write,Node>) -> unit { store(r@v, u8(9)) }\nfn back(r: ref<read,Node>) -> unit { wr1(r) }\n'
show('T8','悪','readのrefを、書く関数へ渡す',F.replace('sum H',FR+'sum H',1)+W.replace('BODY',ZC+'let eb = fin(b); fin(a)'))
P('T9','良','結果を書いても、別の持ち主の事実は残る','let c9 = setv(c, u8(3)); '+SEL('a','b')+'let k2 = setv(k, u8(200)); let ek = fin(k2); '+RNG(252).replace('= k;','= c9;'))
AL='let O { at, mem, life } = k; let q = at; let u = loan_read(life) { |s| let w = ref_from_ptr(write, at, s); store(w@v, u8(3)); let w2 = ref_from_ptr(write, q, s); store(w2@v, u8(%s)); let r = ref_from_ptr(read, at, s); read(r@v) + u8(250) }; '
P('T9','良','同じ根の別のptrで書いた値を、元のptrで読む',ZC+SEL('a','b')+AL%5+END+'u')
P('T9','悪','同じ根の別のptrで書いた後に、前の値に頼る',ZC+SEL('a','b')+AL%200+END+'u')
P('T10','悪','貸出中に渡す',ZC+'let eb = fin(b); let k = loan_read(a) { |r| a }; fin(k)')
P('T11','良','同じ型の根を渡す',SEL('renew(a, u8(4))','b')+ZC+'fin(k)')
P('T12','悪','番地が同じことを、生きている証拠にする',ga+'let k = renew(a9, u8(5)); let eb = fin(b); '+CO+f'let same = addr(at) == addr(old); let v = if (same) {{ {RDQ("old")} }} else {{ u8(0) }}; '+END+'v')
P('T11','悪','欄を指すptrで終える',ZC+SEL('a','b')+CO+'let q = loan_read(life) { |s| let r = ref_from_ptr(read, at, s); ptr_from_ref(r@v) }; let e9 = loan_exclusive_read(life) { |z| destroy(q, z) }; '+END+'u8(0)')
# --- まだ初期化していない確保（raw）
RW=lambda A,B,post:'export(c) fn go(p: bool) -> u8 { match try_allocate_one<u8>() { None => { u8(0) }, Some(g) => { let OneBacking { allocation: m, raw: r } = g; if (p) { '+A+' } else { '+B+' }; '+post+' deallocate(m, r); v }, } }\n'
WB='loan_read(r) { |s| storage_write_byte(s, usize(0), byte(u8(%d))) };'
RB_='let v = loan_read(r) { |s| u8(storage_read_byte(s, usize(0))) };'
show('R1','良','両方の辺でbyteを書いてから読む',RW(WB%1,WB%2,RB_))
show('R1','悪','片方の辺だけでbyteを書いて読む',RW(WB%1,'unit',RB_))
G2=lambda A,B,post:'export(c) fn go(p: bool) -> u8 { match try_allocate_one<u8>() { None => { u8(0) }, Some(g) => { match try_allocate_one<%s>() { None => { let OneBacking { allocation: m, raw: r } = g; deallocate(m, r); u8(0) }, Some(h) => { let k = if (p) { '+A+' } else { '+B+' }; '+post+' }, } }, } }\n'
DR=lambda v:'let OneBacking { allocation: m0, raw: r0 } = '+v+'; deallocate(m0, r0); '
show('R2','良','未初期化の確保を選んで解放する',G2(DR('h')+'g',DR('g')+'h',DR('k')+'u8(1)')%'u8')
show('R2','悪','大きさの違う確保を選び、片方の型で始める',G2(DR('h')+'g',DR('g')+'h','let OneBacking { allocation: m, raw: r } = k; let e = into_slot<u8>(r); deallocate(m, erase_slot<u8>(e)); u8(1)')%'u64')
show('R2','悪','別の確保のAllocationとrawを組む',G2('','','').replace('let k = if (p) {  } else {  }; ','mix(g, h); u8(1)')%'u8'+'fn mix(g: OneBacking, h: OneBacking) -> unit { let OneBacking { allocation: a1, raw: r1 } = g; let OneBacking { allocation: a2, raw: r2 } = h; deallocate(a1, r2); deallocate(a2, r1) }\n')
# --- HeapArray
HA='''struct Buf { data: HeapArray<u8>, used: usize }
fn span_len(b: HeapArray<u8>) -> usize { let n = loan_read(b) { |r| len(array_span(r)) }; release_heap(b); n }
export(c) fn go(p: bool) -> u8 { match try_heap_array<u8>(usize(8)) { None => { u8(0) }, Some(a) => { match try_heap_array<u8>(usize(%d)) { None => { release_heap(a); u8(0) }, Some(b) => { BODY }, } }, } }
'''
def HP(row,k,n,b,z=8): show(row,k,n,(HA%z).replace('BODY',b))
HS='let k = if (p) { release_heap(b); a } else { release_heap(a); b }; '
AT=lambda i,b='k':f'loan_read({b}) {{ |r| read(element(array_span(r), usize({i}))) }}'
HP('H1','良','両方の辺で示せる番号',HS+'let v = '+AT(1)+'; release_heap(k); v',2)
HP('H1','悪','短い方の辺で外に出る番号',HS+'let v = '+AT(7)+'; release_heap(k); v',2)
ST=lambda b,x:f'loan_write({b}) {{ |w| store(element(array_span(w), usize(0)), u8({x})) }}; '
HU='let v = '+AT(0)+'; release_heap(k); v + u8(248)'
HP('H2','測','両方の辺で書いた要素の範囲','let k = if (p) { release_heap(b); '+ST('a',5)+'a } else { release_heap(a); '+ST('b',7)+'b }; '+HU)
HP('H2','悪','片方の辺だけの要素の範囲','let k = if (p) { release_heap(b); '+ST('a',5)+'a } else { release_heap(a); '+ST('b',200)+'b }; '+HU)
HP('H3','良','選んだ後に取り直した範囲を使う',HS+ST('k',4)+'let v = '+AT(0)+'; release_heap(k); v')
HP('H3','悪','範囲を借りたまま入れ替える','let v = loan_write(a) { |w| let s = array_span(w); let o = replace(w, b); let x = read(element(s, usize(0))); release_heap(o); x }; release_heap(a); v')
HP('H3','良','入れ替えた後に取り直す','let v = loan_write(a) { |w| let o = replace(w, b); let s = array_span(w); let x = read(element(s, usize(0))); release_heap(o); x }; release_heap(a); v')
HP('H3','悪','入れ替えた後に、前の長さで読む','let v = loan_write(a) { |w| let o = replace(w, b); release_heap(o); read(element(array_span(w), usize(7))) }; release_heap(a); v',2)
HP('H4','良','選んだ持ち主へ書く',HS+ST('k',4)+'release_heap(k); u8(1)')
HP('H4','悪','readで貸した範囲へ書く',HS+'loan_read(k) { |r| store(element(array_span(r), usize(0)), u8(1)) }; release_heap(k); u8(1)')
HP('H5','悪','選ばない方を忘れる','let k = if (p) { a } else { release_heap(a); b }; release_heap(k); u8(1)')
HP('H5','悪','2度解放する',HS+'release_heap(k); release_heap(k); u8(1)')
BU=lambda x,y:f'let k = if (p) {{ release_heap(b); Buf {{ data: a, used: usize({x}) }} }} else {{ release_heap(a); Buf {{ data: b, used: usize({y}) }} }}; let Buf {{ data, used }} = k; let v = loan_read(data) {{ |r| read(element(array_span(r), used)) }}; release_heap(data); v'
HP('H6','良','数が、どちらの辺でも長さより小さい（定数の範囲）',BU(1,0),2)
HP('H6','良','数が、自分の辺の長さより小さい（組でだけ言える）',BU(7,1),2)
HP('H6','悪','片方の辺で、数が長さを超える',BU(7,7),2)
HP('H7','測','選んだ方に書いても、外の配列の要素の事実は残る',ST('b',3)+'match try_heap_array<u8>(usize(8)) { None => { release_heap(a); release_heap(b); u8(0) }, Some(c) => { let k = if (p) { release_heap(c); a } else { release_heap(a); c }; '+ST('k',200)+'let v = '+AT(0,'b')+'; release_heap(k); release_heap(b); v + u8(252) }, }')
print('期待と違う：',len(miss))
