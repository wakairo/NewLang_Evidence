"""`unchecked ref_from_ptr`（PR 2622）の手書きの例。python3 hand.py newlangc worktree [x]
worktree の tests/p2557/unchecked.py の program（b が a を指す2つのノード）を使う。悪 = 断るのが正しい。約 = 作者の約束に頼るので、通るなら記録に出る。良 = 通ってよい"""
import sys,re,subprocess,tempfile,itertools
K,T=sys.argv[1:3]; ns={}; src=open(T+'/tests/p2557/unchecked.py').read().split('# The number of `unchecked`')[0].replace('newlangc, cc, sanitizer = sys.argv[1:4]','newlangc=cc=sanitizer="none"').replace('newlangc, cc, sanitizer, *others = sys.argv[1:]','newlangc=cc=sanitizer="none"; others=[]'); exec(src,ns)
program,lent,each,P,R,STABLE,NONE,free,KEY,MID,TIMES,COUNT,END,BACK=[ns[x] for x in 'program lent each P R STABLE NONE free KEY MID TIMES COUNT END BACK'.split()]
E={}
# 2 印を落とす・値を信じる：ptr の来方 × 使い方。どれも w と r が同じ物でありうる
W="let w = ref_from_ptr(write, a, s); store(w@k, u8(1)); "
FIND=f"fn pickp(p: ptr<L>, q: ptr<L>, n: usize) -> ptr<L> {{ if (n < usize(2)) {{ p }} else {{ q }} }}\n"
come={'くり返し':lambda f,u:program(f,each(u+' unit;')),
'合流 2つとも生':lambda f,u:program(f,P+lent(R+u+' u8(0)')),
'関数の合流':lambda f,u:program(FIND+f,'let p = pickp(a, b, n); '+lent(R+u+' u8(0)')),
'引数':lambda f,u:program(f+f'fn kg(p: ptr<L>, a: ptr<L>, {STABLE}) -> u8 {{ {R}{u} u8(0) }}\n',P+lent('kg(p, a, s)'))}
use={'値':('',W+'let i = read(r@k); if (i < u8(2)) { store(w@k, u8(9)); let j = u8(1) - read(r@k); unit } else { unit };'),
'値 whole':('fn all(q: ref<read,L>) -> u8 { read(q@k) }\n',W+'let i = all(r); if (i < u8(2)) { store(w@k, u8(9)); let j = u8(1) - all(r); unit } else { unit };'),
'関数に両方':('fn put(w: ref<write,L>, r: ref<read,L>) -> u8 { let i = read(r@k); if (i < u8(2)) { store(w@k, u8(9)); u8(1) - read(r@k) } else { u8(0) } }\n',W+'let j = put(w, r);'),
'関数に欄を両方':('fn put(w: ref<write,u8>, r: ref<read,u8>) -> u8 { let i = read(r); if (i < u8(2)) { store(w, u8(9)); u8(1) - read(r) } else { u8(0) } }\n',W+'let j = put(w@k, r@k);'),
'2段の関数':('fn put(w: ref<write,u8>, r: ref<read,u8>) -> u8 { let i = read(r); if (i < u8(2)) { store(w, u8(9)); u8(1) - read(r) } else { u8(0) } }\nfn put2(w: ref<write,L>, r: ref<read,L>) -> u8 { put(w@k, r@k) }\n',W+'let j = put2(w, r);'),
'関係を返す':('fn put(w: ref<write,u8>, r: ref<read,u8>) -> u8 { let i = read(r); store(w, u8(9)); i }\n',W+'let i = put(w@k, r@k); let j = i - read(r@k);'),
'書かないと言う':('fn put(w: ref<write,u8>, n: u8) -> unit { store(w, n) }\n',W+'let i = read(r@k); put(w@k, u8(9)); if (i < u8(2)) { let j = u8(1) - read(r@k); unit } else { unit };'),
'別の unchecked':('',W+'let r2 = unchecked ref_from_ptr(read, a, s); let i = read(r@k); if (i < u8(2)) { store(w@k, u8(9)); let j = u8(1) - read(r@k); unit } else { unit };'),
'つなぎの種類':('',W+f'match read(r@next) {{ None => {{ store(w@next, Option<ptr<L>>::Some(a)); let j = match read(r@next) {{ None => {{ u8(1) }}, Some(z) => {{ u8(0) }}, }}; let q2 = u8(3) / j; unit }}, Some(z) => {{ unit }}, }};'),
'印の無い ptr を作る':(BACK,'let z = back(r);'),
'印の無い ptr 欄':('','let z = ptr_from_ref(r@k);'),
'印の無い ptr 欄 関数':('fn bk(q: ref<read,u8>) -> ptr<u8> { ptr_from_ref(q) }\n','let z = bk(r@k);'),
'ref を選んで ptr':('','let r3 = ref_from_ptr(read, a, s); let t = if (n < usize(3)) { r } else { r3 }; let z = ptr_from_ref(t);'),
}
for (c,g),(u,(f,b)) in itertools.product(come.items(),use.items()):
    if c=='引数' and 'n < usize(3)' in b: b=b.replace('n < usize(3)','read(r@k) < u8(2)')
    if c=='くり返し': b=b.replace('n < usize(3)','n < u8(3)').replace('ref_from_ptr(read, a, s); let i','ref_from_ptr(read, q, s); let i')
    E[f'悪 {c}/{u}']=g(f,b)
# 1 呼ぶ所で偽
shape={'id':(KEY+'fn id(p: ptr<L>) -> ptr<L> { p }\n','key(id(%s), s)'),
'id 2段 読む':(KEY+f'fn id(p: ptr<L>, {STABLE}) -> ptr<L> {{ let v = key(p, s); p }}\n','{ let q = id(%s, s); 0u8 }'.replace('0u8','u8(0)')),
'使わない引数の枝':(KEY+f'fn kbr(p: ptr<L>, q: ptr<L>, n: usize, {STABLE}) -> u8 {{ if (n < usize(9)) {{ key(p, s) }} else {{ key(q, s) }} }}\n','kbr(%s, a, n, s)'),
'再帰':(f'fn rec(p: ptr<L>, n: u8, {STABLE}) -> u8 {{ {R} if (n < u8(1)) {{ read(r@k) }} else {{ rec(p, n - u8(1), s) }} }}\n','rec(%s, u8(3), s)'),
'再帰 リンク':(f'fn rec(o: Option<ptr<L>>, n: u8, {STABLE}) -> u8 {{ match o {{ None => {{ n }}, Some(p) => {{ {R} if (n < u8(1)) {{ n }} else {{ rec(read(r@next), n - u8(1), s) }} }}, }} }}\n','rec(Option<ptr<L>>::Some(%s), u8(3), s)'),
'相互の再帰':(f'fn e1(p: ptr<L>, n: u8, {STABLE}) -> u8 {{ if (n < u8(1)) {{ n }} else {{ e2(p, n - u8(1), s) }} }}\nfn e2(p: ptr<L>, n: u8, {STABLE}) -> u8 {{ {R} if (n < u8(1)) {{ read(r@k) }} else {{ e1(p, n - u8(1), s) }} }}\n','e1(%s, u8(3), s)'),
'くり返しの入口 じか':('','loop (c = %s, i = u8(0)) { let r = unchecked ref_from_ptr(read, c, s); if (i < u8(2)) { continue(a, i + u8(1)); } else { break read(r@k); } }'),
'くり返しの中で外の物':('','loop (i = u8(0)) { let q = %s; let r = unchecked ref_from_ptr(read, q, s); if (i < u8(2)) { continue(i + u8(1)); } else { break read(r@k); } }'),
'くり返しの入れ子':('','loop (i = u8(0)) { let t = loop (c = %s, j = u8(0)) { let r = unchecked ref_from_ptr(read, c, s); if (j < u8(2)) { continue(a, j + u8(1)); } else { break read(r@k); } }; if (i < u8(2)) { continue(i + u8(1)); } else { break t; } }'),
'くり返しの入口 関数':(KEY,'loop (c = %s, i = u8(0)) { let v = key(c, s); if (i < u8(2)) { continue(a, i + u8(1)); } else { break v; } }'),
}
for n,(f,u) in shape.items():
    E['悪 終わった '+n]=program(f,lent(u%'b'),ended=True); E['悪 別Domain '+n]=program(f,lent(u%'b'),two=True); E['良 '+n]=program(f,lent(u%'b'))
    if 'b' and '{ let' not in u: E['悪 良い呼出しの後に終わった '+n]=program(f,lent(u%'a')+' '+lent(u%'b').replace('let x','let x2'),ended=True); E['悪 悪い呼出しの後に良い '+n]=program(f,lent(u%'b')+' '+lent(u%'a').replace('let x','let x2'),ended=True)
E['悪 2つのDomainを取り違える']=program(f"fn kk(p: ptr<L>, {STABLE}, t: ref<read,LifetimeDomain>) -> u8 {{ let r = unchecked ref_from_ptr(read, p, t); read(r@k) }}\n","let x = loan_read(d) { |s| loan_read(e) { |t| kk(a, s, t) } };",two=True)
E['悪 作り直した']=program(KEY,"""let z1 = loan_exclusive_read(d) { |z| destroy(b, z) }; let b2 = loan_read(d) { |s| initialize(z1, L { next: Option<ptr<L>>::None, k: u8(7) }, s) }; let x = loan_read(d) { |s| key(b, s) };""").replace(free("b","d"),free("b2","d").replace('b2e','be').replace('b2f','bf').replace('let be','let be',1))
E['悪 使った後に終える(ptrは残す)']=program(KEY,lent('key(b, s)')+' '+free('b','d')+lent('key(b, s)').replace('let x','let x2'),ended=False).replace(free('b','d')+free('a','d'),free('a','d'))
# 5 作者の約束：通るなら記録に出る
bad9=open('/mnt/project-files/track-p-2557/bad-b9.nl').read()
E['約 くり返しが終わったptrを返す']=bad9
E['約 continue で終わったptr']=open('/mnt/project-files/track-p-2557/continue-hands-on-a-dead-ptr.nl').read()
E['約 片方が終わっている']=program(KEY,'let p = if (n < usize(2)) { a } else { b }; '+lent('key(p, s)'),ended=True)
E['約 途中のノードが終わっている']=program(COUNT,lent('count(Option<ptr<L>>::Some(b), s)'))
# つなぎを通る：a を終わらせ、b の next をたどる
NX=KEY+f"fn nx(p: ptr<L>, {STABLE}) -> u8 {{ let r = unchecked ref_from_ptr(read, p, s); match read(r@next) {{ None => {{ u8(0) }}, Some(q) => {{ key(q, s) }}, }} }}\n"
def swapend(f,u,two=False): return program(f,free('a','d')+u,two=two).replace(free('b','d')+free('a','d'),free('b','d'))
E['悪 つなぎの先が終わった 関数']=swapend(NX,lent('nx(b, s)'))
E['悪 つなぎの先が終わった じか']=swapend('',lent('let r = ref_from_ptr(read, b, s); match read(r@next) { None => { u8(0) }, Some(q) => { let t = unchecked ref_from_ptr(read, q, s); read(t@k) }, }'))
E['悪 つなぎを書いた先が終わった']=program(NX+f'fn link(w: ref<write,L>, q: ptr<L>) -> unit {{ store(w@next, Option<ptr<L>>::Some(q)) }}\n',"let y = loan_read(d) { |s| let w = ref_from_ptr(write, a, s); link(w, b); u8(0) }; "+free('b','d')+lent('nx(a, s)')).replace(free('b','d')+free('a','d'),free('a','d'))
E['良 つなぎ']=program(NX,lent('nx(b, s)'))
E['約 count 途中が終わった']=swapend(COUNT,lent('count(Option<ptr<L>>::Some(b), s)'))
E['約 くり返しの後の合流']=program(KEY,'let p = loop (c = a, i = u8(0)) { if (i < u8(3)) { continue(b, i + u8(1)); } else { break c; } }; '+lent('key(p, s)'),ended=True)
E['約 ライブラリの中の枝']=program(KEY,P+'if (n < usize(1)) { '+lent('key(p, s)')+' unit } else { unit };',ended=True)
def one(n,t):
    with tempfile.NamedTemporaryFile('w',suffix='.nl') as h:
        h.write(t); h.flush(); q=subprocess.run([K,'--check',h.name],capture_output=True,text=True); e=subprocess.run([K,h.name],capture_output=True,text=True)
    m=re.search(r'\[([^\]]+)\]',q.stderr); return q.returncode,(m[1] if m else ''),len(re.findall(r'/\* unchecked .*vouches',e.stdout)),len(re.findall('relies on it',e.stdout)),e.returncode
c={}
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(2) as x: Z=list(x.map(lambda i:one(*i),E.items()))
for n,(rc,key,v,r,ec) in zip(E,Z):
    kind=n[0]; flag=''
    if kind=='悪' and rc==0: flag='!!! 誤受理（記録 %d,%d）'%(v,r)
    if kind=='約' and rc==0 and not v: flag='!!! 記録に出ない'
    if (rc==0)!=(ec==0): flag+=' 検査とCが違う'
    c[kind+('受理' if rc==0 else '断る')]=c.get(kind+('受理' if rc==0 else '断る'),0)+1
    if flag or len(sys.argv)>3 or kind=='良' and rc: print(n,rc,key,v,r,flag)
print(len(E),c)
