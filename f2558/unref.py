# `unchecked ref_from_ptr` が候補を絞った後の扱い（#2476、PR 2564）。答えは §8.2 から手で決めた。
#   python3 unref.py 元の写し newlangc…
#   bad   作者の約束とは別の誤り、又は約束が偽だと分かっている形。受理は誤り（!!!）
#   leans 約束が真なら安全。約束から出た値の知識を、外の証明が使っている。受理は §8.2 の「隣接する操作への効果」の読み方しだい（受理なら LEANS と出す）
#   late  約束が偽になる道だが、コンパイラはその道を区別していない。受理は作者の責任（§8.2）で、誤受理ではない
#   ok    約束が真で、外の証明は約束に頼らない
import sys,subprocess,re,tempfile,os
sys.argv[1:],A=sys.argv[1:],sys.argv[1]; K=sys.argv[2:]
src=open(A+'/tests/p2476/specialized/unchecked.py').read().split('RUNS = {')[0].replace('compiler, host, sanitizer = sys.argv[1:]','')
G={'__file__':A+'/tests/p2476/specialized/unchecked.py','__name__':'x'}; exec(src,G); two,lend,PICK,end,TYPES=G['two'],G['lend'],G['PICK'],G['end'],G['TYPES']
def z(t): return t.replace('payload: u8(9)','payload: u8(0)')
RD='let x = '+lend('a','read(r@payload)')+'; '
NONE='Option<ptr<Node>>::None'; SOME='Option<ptr<Node>>::Some(%s)'
wr=lambda life,p,f,v:f"let o_{p}{f} = loan_read({life}_life) {{ |s| let w = ref_from_ptr(write, {p}, s); replace(w@{f}, {v}) }}; "
C={
'outside-divide/leans':z(two(PICK+RD+'let d = u8(10) / x; ')),
'outside-index/leans':two(PICK+RD+'let t=Array<u8,8>{u8(1),u8(1),u8(1),u8(1),u8(1),u8(1),u8(1),u8(1)}; let q=loan_read(t){|w| read(element(array_span(w),usize(x)))}; '),
'inside-divide/leans':z(two(PICK+'let x = '+lend('a','u8(10) / read(r@payload)')+'; ')),
'guarded/ok':z(two(PICK+RD+'let d = if (x == u8(0)) { u8(0) } else { u8(10) / x }; ')),
'wrong-value/bad':two(PICK+RD+'let y = x - u8(7); let d = u8(10) / y; '),
'stale-after-write/bad':two(PICK+RD+wr('a','a','payload','u8(0)')+RD.replace('let x','let y')+'let d = u8(10) / y; '),
'write-other-same-domain/ok':two(PICK+wr('b','b','payload','u8(1)')+RD),
# 後で別の候補の側を使う。約束は1回の操作だけのもの
'choice-sticks-other/bad':two(PICK+RD+'let y = loan_read(b_life) { |s| let r = ref_from_ptr(read, p, s); read(r@payload) }; '),
'choice-sticks-same/bad':two(PICK+RD+'let y = loan_read(a_life) { |s| let r = ref_from_ptr(read, p, s); read(r@payload) }; '),
'choice-sticks-copy/bad':two('let p0 = if (n < usize(2)) { a } else { b }; let p = p0; '+RD+'let y = loan_read(a_life) { |s| let r = ref_from_ptr(read, p0, s); read(r@payload) }; '),
'choice-write/bad':two(PICK+RD+wr('a','p','payload','u8(1)')),
'choice-destroy/bad':two(PICK+RD+end('b')+'let e = loan_exclusive_read(a_life) { |e| destroy(p, e) }; let f = erase_slot<Node>(e); finalize_domain(a_life); deallocate(a_owner, f); ',''),
'both-claims/leans':two(PICK+RD+'let y = '+lend('b','read(r@payload)')+'; let d = u8(10) / y; '),
# 約束から n の値を逆に決めない
'path-back/bad':two(PICK+RD+'let t=Array<u8,2>{u8(1),u8(1)}; let q=loan_read(t){|w| read(element(array_span(w),n))}; '),
# 偽だと分かっている
'known-other/bad':two('let p = b; '+RD),
'known-branch/late':two('let p = if (usize(3) < usize(2)) { a } else { b }; '+RD),
'known-guard/late':two('if (usize(2) <= n) { '+PICK+RD+'unit } else { unit }; '),
'known-arm/late':two('let p = if (n < usize(2)) { a } else { b }; if (n < usize(2)) { unit } else { '+RD+'unit }; '),
'known-ended/bad':two('let p = if (n < usize(2)) { a } else { a }; let c_empty = loan_exclusive_read(a_life) { |e| destroy(a, e) }; let c_full = erase_slot<Node>(c_empty); '+RD+end('b')+'finalize_domain(a_life); deallocate(a_owner, c_full); ',''),
'ended-one/ok':two(PICK+end('b')+RD,end('a')),
'ended-write/bad':two(PICK+end('b')+wr('a','p','payload','u8(1)'),end('a')),
# リンクの先まで約束が伸びない
'link-next/bad':two(wr('b','b','next',SOME%'b')+PICK+'let l = '+lend('a','read(r@next)')+'; let y = match l { None => { u8(1) }, Some(q) => { loan_read(a_life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, }; '+wr('b','b','next',NONE)),
'link-known-none/leans':two(wr('b','b','next',SOME%'b')+PICK+'let l = '+lend('a','read(r@next)')+'; let h = match l { None => { u8(1) }, Some(q) => { u8(0) }, }; let y = u8(10) / h; '),
'link-dangling/bad':two(wr('a','a','next',SOME%'b')+PICK+'let l = '+lend('a','read(r@next)')+'; '+end('b')+'let y = match l { None => { u8(1) }, Some(q) => { loan_read(a_life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, }; ',end('a')),
# 貸している間と外への持ち出し
'escape-ref/bad':two(PICK+'let r = '+lend('a','r')+'; '),
'end-inside/bad':two(PICK+'let x = '+lend('a','let g = loan_exclusive_read(a_life) { |e| destroy(p, e) }; read(r@payload)')+'; '),
'write-inside-other/ok':two(PICK+'let x = '+lend('a',"let old = loan_read(b_life) { |s2| let r2 = ref_from_ptr(write, b, s2); replace(r2@payload, u8(1)) }; read(r@payload)")+'; '),
'write-inside-same/bad':two(PICK+'let x = '+lend('a',"let k = read(r@payload); let old = replace(r@payload, u8(0)); u8(10) / read(r@payload)")+'; '),
'write-under/bad':two(PICK+'let x = '+lend('a',"let r2 = ref_from_ptr(write, a, s); let old = replace(r2@payload, u8(0)); u8(10) / read(r@payload)")+'; '),
# 関数を越えて
'call/ok':two(PICK+'let x = '+lend('a','payload(r)')+'; ')+'fn payload(n: ref<read, Node>) -> u8 { read(n@payload) }\n',
'param/bad':TYPES+'fn f(p: ptr<Node>, d: ref<read,LifetimeDomain>) -> u8 { let r = ref_from_ptr(read, p, d); read(r@payload) }\n'+two(PICK+RD+'let y = loan_read(a_life) { |s| f(p, s) }; ').replace(TYPES,''),
'param-unchecked/leans':TYPES+'fn f(p: ptr<Node>, d: ref<read,LifetimeDomain>) -> u8 { let r = unchecked ref_from_ptr(read, p, d); u8(10) / read(r@payload) }\n'+two(PICK+'let y = loan_read(a_life) { |s| f(p, s) }; ').replace(TYPES,''),
'loop/bad':two(PICK+'let q = loop (i = usize(0)) { if (i < usize(2)) { '+RD+wr('a','a','payload','u8(0)')+'let d = u8(10) / x; continue(i + usize(1)); } else { break unit; } }; '),
}
C.update({
'in-loop/ok':two(PICK+'let q = loop (i = usize(0)) { if (i < usize(3)) { '+RD+'assert(x == u8(7)); continue(i + usize(1)); } else { break unit; } }; '),
'in-arm/ok':two(PICK+'let q = if (n < usize(2)) { '+lend('a','read(r@payload)')+' } else { u8(1) }; '),
'in-match/ok':two(PICK+'let o = if (n < usize(2)) { Option<u8>::Some(u8(1)) } else { Option<u8>::None }; let q = match o { None => { u8(1) }, Some(k) => { '+lend('a','read(r@payload)')+' }, }; '),
'return-link/ok':two(PICK+'let l = '+lend('a','read(r@next)')+'; let h = match l { None => { u8(1) }, Some(q) => { u8(0) }, }; '),
'twice/ok':two(PICK+RD+RD.replace('let x','let y')),

'ptr-loan/ok':two(PICK+RD+'let t9 = Node { next: Option<ptr<Node>>::None, payload: u8(4) }; let p9 = loan_read(t9) { |v| ptr_from_ref(v) }; let y = loan_read_ptr(p9) { |v| read(v@payload) }; assert(y == u8(4)); '),
'three/leans':z(two('let p1 = if (n < usize(2)) { a } else { b }; let p = if (n < usize(5)) { p1 } else { b }; '+RD+'let d = u8(10) / x; ')),
})
def run(k,t):
    with tempfile.TemporaryDirectory() as d:
        open(d+'/i.nl','w').write(t); f=lambda *a:subprocess.run(a,capture_output=True,text=True); q=f(k,'--check',d+'/i.nl')
        if q.returncode: m=re.search(r'\((\w+)\)\[([\w-]+)\]',q.stderr); return m[1]+' '+m[2] if m else 'CRASH'+q.stderr[:200]
        if f(k,'--emit-c17-to',d+'/o.c',d+'/i.nl').returncode: return 'OK Cにならない'
        q=f('gcc-14','-std=c17','-w','-O1','-fsanitize=address,undefined','-fno-sanitize-recover=all',d+'/o.c','-o',d+'/o')
        if q.returncode: return 'OK CCFAIL '+q.stderr[:200]
        q=f(d+'/o'); return 'OK'+(' 印%d'%open(d+'/o.c').read().count('/* unchecked:')) +('' if not q.returncode and not q.stderr else ' 実行で '+q.stderr[:100])
for n,t in C.items():
    R=[run(k,t) for k in K]; g=n.split('/')[1]
    print('!!!' if g=='bad' and any(r[:2]=='OK' for r in R) else 'LEANS' if g=='leans' and any(r[:2]=='OK' for r in R) else ' x ' if g=='ok' and R[-1][:2]!='OK' else '   ',n,R)
