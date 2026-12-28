"""再帰の中で、配列の要素の ref から作った ptr を、使う形と外へ渡す形の試し（#2557）。 pointer_use.py NEWLANGC"""
import subprocess, sys, tempfile
D='''struct Bag { items: HeapArray<usize>, count: usize }
fn seen(p: ptr<usize>, d: ref<read,LifetimeDomain>) -> usize { let r = ref_from_ptr(read, p, d); read(r) }
fn echo(p: ptr<usize>) -> ptr<usize> { p }
'''
M='fn main() -> unit { match try_heap_array<usize>(usize(4)) { None => { unit }, Some(h) => { let b = Bag { items: h, count: usize(0) }; loan_write(b) { |w| %s }; let Bag { items, count } = b; release_heap(items); }, } }\n'
CALL=M%'let s = array_span(w@items); if (usize(1) < len(s)) { f(element(s, usize(1)), u32(2)); } else { unit }'
X=[]
def f(name,sig,body,main,extra=''): X.append((name,D+extra+f'fn f({sig}) {body}\n'+main))
A='a: ref<write,usize>, n: u32'; T='if (n == u32(0)) { unit } else { f(a, n - u32(1)) }'
f('自分のdomainで読む',A,'-> unit { let p = ptr_from_ref(a); let life = lifetime_domain(); let v = loan_read(life) { |s| seen(p, s) }; finalize_domain(life); '+T+' }',CALL)
f('loan_read_ptr',A,'-> unit { let p = ptr_from_ref(a); let v = loan_read_ptr(p) { |q| read(q) }; '+T+' }',CALL)
f('結果にptr',A,'-> ptr<usize> { let p = ptr_from_ref(a); if (n == u32(0)) { p } else { f(a, n - u32(1)) } }',CALL)
f('結果にOption<ptr>',A,'-> Option<ptr<usize>> { let p = ptr_from_ref(a); if (n == u32(0)) { Option<ptr<usize>>::Some(p) } else { f(a, n - u32(1)) } }',CALL)
f('ptrの引数','a: ref<write,usize>, q: ptr<usize>, n: u32','-> unit { let p = ptr_from_ref(a); if (n == u32(0)) { unit } else { f(a, p, n - u32(1)) } }','fn main() -> unit { unit }\n')
f('ptrを要素に書く','a: ref<write,usize>, s: span<write,ptr<usize>>, n: u32','-> unit { let p = ptr_from_ref(a); if (usize(0) < len(s)) { store(element(s, usize(0)), p); } else { unit }; if (n == u32(0)) { unit } else { f(a, s, n - u32(1)) } }','fn main() -> unit { unit }\n')
f('ptrへのref','a: ref<write,usize>, s: ref<write,ptr<usize>>, n: u32','-> unit { let p = ptr_from_ref(a); store(s, p); if (n == u32(0)) { unit } else { f(a, s, n - u32(1)) } }','fn main() -> unit { unit }\n')
f('addrを返す',A,'-> uintptr { let p = ptr_from_ref(a); if (n == u32(0)) { addr(p) } else { f(a, n - u32(1)) } }',CALL)
f('Cへptr',A,'-> unit { let p = ptr_from_ref(a); keep(p); '+T+' }',CALL,'unchecked extern(c) fn keep(p: ptr<usize>) -> unit;\n')
f('入替えの後に読む','t: ref<write,Bag>, a: ref<write,usize>, n: u32','-> unit { let p = ptr_from_ref(a); match try_heap_array<usize>(usize(1)) { None => { unit }, Some(h) => { release_heap(replace(t@items, h)); }, }; let q = echo(p); if (n == u32(0)) { unit } else { f(t, a, n - u32(1)) } }','fn main() -> unit { unit }\n')
for n,s in X:
    h=tempfile.NamedTemporaryFile('w',suffix='.nl'); h.write(s); h.flush(); e=subprocess.run([sys.argv[1],'--check',h.name],capture_output=True,text=True); print(n,e.returncode,e.stderr.split('\n')[0][:200])
