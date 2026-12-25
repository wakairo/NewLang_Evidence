# t@used read directly (#2506), then changed through a write loan, a call or a move: the old check must not count
import subprocess,sys
P='''struct Text { data: HeapArray<u8>, used: usize }
fn see(x: u8) -> unit { unit }
fn bump(t: ref<write,Text>) -> unit { store(t@used, usize(9)) }
fn keep(t: ref<write,Text>) -> unit { unit }
fn swap2(t: Text) -> Text { let Text { data, used } = t; Text { data: data, used: usize(9) } }
'''
U='loan_read(t) { |r| let s = array_span(r@data); if (%s < len(s)) { see(read(element(s, %s))) } else { unit } };'
C={'direct':('let u = t@used; '+U%('u','u'),'let u = t@used; '+U%('u','(u + usize(1))')),
'same':('let u = t@used; let v = t@used; '+U%('u','v'),'let u = t@used; loan_write(t) { |w| store(w@used, usize(9)) }; let v = t@used; '+U%('u','v')),
'call':('let u = t@used; loan_write(t) { |w| bump(w) }; let v = t@used; '+U%('v','v'),'let u = t@used; loan_write(t) { |w| bump(w) }; let v = t@used; '+U%('u','v')),
'arm':('let u = t@used; let v = t@used; '+U%('v','u'),'let u = t@used; if (c) { loan_write(t) { |w| store(w@used, n) } } else { unit }; let v = t@used; '+U%('u','v')),
}
M=[('move','let u = t@used; let x = swap2(t); let v = x@used; loan_read(x) { |r| let s = array_span(r@data); if (%s < len(s)) { see(read(element(s, v))) } else { unit } }; let Text { data, used } = x; release_heap(data);')]
def prog(b,e='let Text { data, used } = t; release_heap(data);'):
    return P+f'fn f(c: bool, n: usize) -> unit {{ let a = match try_heap_array<u8>(n) {{ None => {{ return unit; }}, Some(x) => {{ x }}, }}; let t = Text {{ data: a, used: usize(1) }}; {b} {e} unit }}\nfn main() -> unit {{ f(true, usize(3)); f(false, usize(0)) }}\n'
L=[(n,prog(g),prog(b)) for n,(g,b) in C.items()]+[(n,prog(b%'v',''),prog(b%'u','')) for n,b in M]
for n,g,b in L:
    r=[]
    for t in (g,b):
        q=subprocess.run([sys.argv[1],'/dev/stdin'],input=t,capture_output=True,text=True); r.append(q.stderr[:150] if q.returncode else 'OK')
    print(n,r)
