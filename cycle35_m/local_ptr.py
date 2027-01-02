import subprocess,re
M='fn main() -> unit { unit }\n'
NL='struct Node { next: Option<ptr<Node>>, v: u8 }\n'
R='fn read_it(p: ptr<u32>) -> u32 { loan_read_ptr(p) { |r| read(r) } }\n'
LP='let p = loan_read(x) { |r| ptr_from_ref(r) }; '
HEAP='match try_allocate_one<u32>() { None => { u32(0) }, Some(g) => { let OneBacking { allocation: m, raw } = g; let e = into_slot<u32>(raw); let d = lifetime_domain(); let p = loan_read(d) { |s| initialize(e, u32(5), s) }; let v = %s; let z = loan_exclusive_read(d) { |k| destroy(p, k) }; finalize_domain(d); deallocate(m, erase_slot<u32>(z)); v }, }'
C={
'a 関数で借り直す（良）':R+'fn go() -> u32 { let x = u32(5); '+LP+'read_it(p) }\n'+M,
'a 定義だけ':R+M,
'a 分けない':'fn go() -> u32 { let x = u32(5); '+LP+'loan_read_ptr(p) { |r| read(r) } }\n'+M,
'a 誤：変数のscopeが終わった後':R+'fn go() -> u32 { let y = u32(1); let p = { let x = u32(5); loan_read(x) { |r| ptr_from_ref(r) } }; read_it(p) }\n'+M,
'分けない 誤：scopeが終わった後':'fn go() -> u32 { let p = { let x = u32(5); loan_read(x) { |r| ptr_from_ref(r) } }; loan_read_ptr(p) { |r| read(r) } }\n'+M,
'a heapのptrを渡す':R+'fn go() -> u32 { '+HEAP%'read_it(p)'+' }\n'+M,
'分けない heapのptrを loan_read_ptr':'fn go() -> u32 { '+HEAP%'loan_read_ptr(p) { |r| read(r) }'+' }\n'+M,
'b 2つから選ぶ':'fn go(c: bool) -> u32 { let x = u32(5); let y = u32(6); let p = loan_read(x) { |r| ptr_from_ref(r) }; let q = loan_read(y) { |r| ptr_from_ref(r) }; let k = if (c) { p } else { q }; loan_read_ptr(k) { |r| read(r) } }\n'+M,
'b 同じ物から選ぶ':'fn go(c: bool) -> u32 { let x = u32(5); '+LP+'let q = p; let k = if (c) { p } else { q }; loan_read_ptr(k) { |r| read(r) } }\n'+M,
'b 腕の中で借り直す':'fn go(c: bool) -> u32 { let x = u32(5); let y = u32(6); let p = loan_read(x) { |r| ptr_from_ref(r) }; let q = loan_read(y) { |r| ptr_from_ref(r) }; if (c) { loan_read_ptr(p) { |r| read(r) } } else { loan_read_ptr(q) { |r| read(r) } } }\n'+M,
'b 誤：片方のscopeが終わった':'fn go(c: bool) -> u32 { let x = u32(5); let p = loan_read(x) { |r| ptr_from_ref(r) }; let q = { let y = u32(6); loan_read(y) { |r| ptr_from_ref(r) } }; let k = if (c) { p } else { q }; loan_read_ptr(k) { |r| read(r) } }\n'+M,
'代わり refの仮引数':'fn rd(r: ref<read,u32>) -> u32 { read(r) }\nfn go() -> u32 { let x = u32(5); '+LP+'loan_read_ptr(p) { |r| rd(r) } }\n'+M,
'b heapの2つから選び ref_from_ptr':'fn pick(c: bool, p: ptr<u32>, q: ptr<u32>, s: ref<read,LifetimeDomain>) -> u32 { let k = if (c) { p } else { q }; let r = ref_from_ptr(read, k, s); read(r) }\n'+M,
}
for n,s in C.items():
    open('/tmp/lp.nl','w').write(s); r=subprocess.run(['/tmp/b/newlangc','--check','/tmp/lp.nl'],capture_output=True,text=True)
    m=re.search(r'\[([A-Z0-9-]+)\]: ([^\n]*)',r.stderr); print(n,'|','通る' if not r.returncode else m[1]+' '+m[2])
print('--')
C={
'b matchで選ぶ':'sum S { A, B }\nfn go(c: S) -> u32 { let x = u32(5); let y = u32(6); let p = loan_read(x) { |r| ptr_from_ref(r) }; let q = loan_read(y) { |r| ptr_from_ref(r) }; let k = match c { A => { p }, B => { q }, }; loan_read_ptr(k) { |r| read(r) } }\n'+M,
'b Option で両方Some':'fn go(c: bool) -> u32 { let x = u32(5); let y = u32(6); let p = loan_read(x) { |r| ptr_from_ref(r) }; let q = loan_read(y) { |r| ptr_from_ref(r) }; let k = if (c) { Option<ptr<u32>>::Some(p) } else { Option<ptr<u32>>::Some(q) }; match k { None => { u32(0) }, Some(t) => { loan_read_ptr(t) { |r| read(r) } }, } }\n'+M,
'b 条件が定数':'fn go() -> u32 { let x = u32(5); let y = u32(6); let p = loan_read(x) { |r| ptr_from_ref(r) }; let q = loan_read(y) { |r| ptr_from_ref(r) }; let k = if (true) { p } else { q }; loan_read_ptr(k) { |r| read(r) } }\n'+M,
'b heapの同じ関数内で選ぶ':'fn two(p: ptr<u32>, q: ptr<u32>, c: bool, s: ref<read,LifetimeDomain>) -> u32 { let k = if (c) { p } else { q }; let r = ref_from_ptr(read, k, s); read(r) }\n'+M,
'b structの変数から選ぶ':NL.replace('next: Option<ptr<Node>>, ','')+'fn go(c: bool) -> u8 { let x = Node { v: u8(1) }; let y = Node { v: u8(2) }; let p = loan_read(x) { |r| ptr_from_ref(r) }; let q = loan_read(y) { |r| ptr_from_ref(r) }; let k = if (c) { p } else { q }; loan_read_ptr(k) { |r| read(r@v) } }\n'+M,
'b link型の変数から選ぶ':NL+'fn go(c: bool) -> u8 { let x = Node { next: Option<ptr<Node>>::None, v: u8(1) }; let y = Node { next: Option<ptr<Node>>::None, v: u8(2) }; let p = loan_read(x) { |r| ptr_from_ref(r) }; let q = loan_read(y) { |r| ptr_from_ref(r) }; let k = if (c) { p } else { q }; loan_read_ptr(k) { |r| read(r@v) } }\n'+M,
}
for n,s in C.items():
    open('/tmp/lp.nl','w').write(s); r=subprocess.run(['/tmp/b/newlangc','--check','/tmp/lp.nl'],capture_output=True,text=True)
    m=re.search(r'\[([A-Z0-9-]+)\]: ([^\n]*)',r.stderr); print(n,'|','通る' if not r.returncode else m[1]+' '+m[2])
