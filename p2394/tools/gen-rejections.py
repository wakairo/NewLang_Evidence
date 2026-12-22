exec(open('/tmp/w/gen1.py').read().split("w('l1-basic'")[0])
D='/tmp/w/n/'
def w(n,t): open(D+n+'.nl','w').write(t)
open2="let OneBacking { allocation, raw } = second; let e2 = into_slot<Counter>(raw); let life2 = lifetime_domain(); let p2 = loan_read(life2) { |s2| initialize(e2, Counter { amount: u8(9) }, s2) }; "
end2=" let x2 = loan_exclusive_read(life2) { |ending| destroy(p2, ending) }; let f2 = erase_slot<Counter>(x2); finalize_domain(life2); deallocate(allocation, f2); v"
def full(b): return open2+"let v = loan_read(life2) { |s2| "+b+" };"+end2
good="let a = read(ref_from_ptr(read, p1, stable)); let b = read(ref_from_ptr(read, p2, s2)); assert(b@amount == u8(9)); a"
w('1-pos',dom(al(R,full(good)))+m7) if 'm7' in globals() else None
m7=MAIN%(7,7)
w('1-pos',dom(al(R,full(good)))+m7)
w('1-other-domain',dom(al(R,full(good.replace('p1, stable','p1, s2'))))+m7)
w('1-other-root',dom(al(R,full(good.replace('p2, s2','p2, stable'))))+m7)
w('1-mode',dom(al(R,REL+"replace(ref_from_ptr(read, p1, stable), Counter { amount: u8(7) })"))+m7)
w('1-unfinished',dom(al(R,"let OneBacking { allocation, raw } = second; "+R))+m7)
w('1-unfinished-domain',dom(al(R,full(good).replace("finalize_domain(life2);","")))+m7)
w('1-ended-scope',dom(al(R,open2+"let v = "+R+"; let bad = loan_read(life2) { |s2| ref_from_ptr(read, p2, s2) };"+end2))+m7)
w('1-end-outer',dom(al(R,REL+"let x1 = loan_exclusive_read(life1) { |ending| destroy(p1, ending) }; "+R))+m7)
G="sum S { A, B(u8), C }\n"
M="fn main() -> unit { let s = S::B(u8(5)); let v = loan_write(s) { |r| f(r) }; assert(v == u8(5)); let n = S::A; let u = loan_write(n) { |r| f(r) }; assert(u == u8(9)); unit }\n"
def two(n,b,a="A => { return u8(9); }",h='',mode='write'): w(n,G+h+"fn f(r: ref<%s,S>) -> u8 { match r { %s, B(p) => { %s }, C => { u8(3) }, } }\n"%(mode,a,b)+M.replace('loan_write','loan_'+mode))
two('2-pos',"let x = read(p); return x;")
two('2-occurrence',"let o = replace(r, S::A); let x = read(p); return x;")
two('2-occurrence-pos',"let x = read(p); let o = replace(r, S::A); return x;")
two('2-mode',"let x = replace(p, u8(5)); return x;",mode='read')
w('2-escape',G+"fn f(r: ref<write,S>) -> ref<read,u8> { match r { A => { return r; }, B(p) => { return p; }, C => { return r; }, } }\n fn main() -> unit { unit }\n")
w('2-stale-loop',G+"fn main() -> unit { let s = S::B(u8(5)); let g = u8(1); let v = loan_read(s) { |r| let q = loop (i = usize(0)) { match r { A => { break u8(1); }, B(p) => { break p; }, C => { break u8(3); }, } }; read(q) }; unit }\n")
w('2-return-loan',G+"fn main() -> unit { let s = S::B(u8(5)); loan_read(s) { |r| match r { A => { return unit; }, B(p) => { unit }, C => { unit }, } }; unit }\n")
two('2-result-type',"let x = read(p); return usize(1);")
H="fn h(p: ref<read,u8>) -> u8 { read(p) }\n"
two('3-pos',"h(p)",h=H,mode='read')
two('3-occurrence',"let o = replace(r, S::A); hw(p)",h="fn hw(p: ref<write,u8>) -> u8 { read(p) }\n")
two('3-occurrence-pos',"let x = hw(p); let o = replace(r, S::A); x",h="fn hw(p: ref<write,u8>) -> u8 { read(p) }\n")
two('3-mode',"h(p)",h="fn h(p: ref<write,u8>) -> u8 { replace(p, u8(5)) }\n",mode='read')
two('3-mode-pos',"h(p)",h="fn h(p: ref<write,u8>) -> u8 { replace(p, u8(5)) }\n")
two('3-type',"h(p)",h="fn h(p: ref<read,usize>) -> u8 { u8(5) }\n",mode='read')
two('3-escape',"let q = h(p); read(q)",h="fn h(p: ref<read,u8>) -> ref<read,u8> { p }\n",mode='read')
two('3-both',"k(p, r)",h="fn k(p: ref<write,u8>, r: ref<write,S>) -> u8 { let o = replace(r, S::A); read(p) }\n")
two('3-both-order',"k(p, r)",h="fn k(p: ref<write,u8>, r: ref<write,S>) -> u8 { let x = read(p); let o = replace(r, S::A); x }\n")
