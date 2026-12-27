import subprocess,re,sys
S='''struct Q { u: u8, v: u8 }
struct P { x: u8, y: u8, q: Q }
struct Buf { data: HeapArray<P>, used: usize }
fn f(b: ref<write,Buf>, c: ref<write,Buf>, i: usize, j: usize, n: u8) -> u8 { let s = array_span(b@data); let t = array_span(c@data); if (i < len(s) && j < len(t)) { let e = element(s, i); if (read(e@x) == u8(0)) { return u8(0); } else { unit }; let d = element(t, j); store(d@%s, n); u8(8) / read(e@x) } else { u8(0) } }
fn relay(b: ref<write,Buf>, c: ref<write,Buf>, i: usize, j: usize, n: u8) -> u8 { f(b, c, i, j, n) }
fn put(b: ref<write,Buf>) -> unit { let s = array_span(b@data); if (usize(1) < len(s)) { let e = element(s, usize(1)); store(e@x, u8(2)); unit } else { unit } }
fn main() -> unit { match try_heap_array<P>(usize(2)) { None => { unit }, Some(h) => { let m = Buf { data: h, used: usize(0) }; let z = loan_write(m) { |p| put(p); %s }; assert(z == u8(%d)); let Buf { data, used } = m; release_heap(data) }, } }
'''
for N in sys.argv[1:]:
    print(N)
    for name,fl,call,exp in (('同じ欄、同じ物','x','f(p, p, usize(1), usize(1), u8(0))',0),('同じ欄、中継','x','relay(p, p, usize(1), usize(1), u8(0))',0),('同じ欄、同じ物、0でない','x','f(p, p, usize(1), usize(1), u8(4))',2),('同じ物、別の要素','x','f(p, p, usize(1), usize(0), u8(0))',4),('ほかの欄、同じ物','y','relay(p, p, usize(1), usize(1), u8(0))',4)):
        t=S%(fl,call,exp); open('h.nl','w').write(t); q=subprocess.run([N,'--check','h.nl'],capture_output=True,text=True); r='断る '+q.stderr[:130].replace('\n',' ')
        if not q.returncode:
            e=subprocess.run([N,'--emit-c17-to','h.c','h.nl'],capture_output=True,text=True); r='受理、Cにならない '+e.stderr[:100]
            if not e.returncode: g=subprocess.run('gcc-14 -w -O1 -fsanitize=address,undefined -fno-sanitize-recover=all h.c -o h && ./h',shell=True,capture_output=True,text=True); r='受理、実行 '+str(g.returncode)+g.stderr[:80]
        print(' ',name,r)
