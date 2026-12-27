import subprocess
P={}
P['数を1つ減らす']='''fn f(n: usize) -> usize { if (n == usize(0)) { return usize(0); } else { unit }; let r = f(n - usize(1)); if (r < usize(100000000)) { r + n % usize(3) } else { r } }
fn main() -> unit { let r = f(usize(DEPTH)); unit }'''
P['木をたどる']='''struct Node { left: usize, right: usize, value: usize }
fn count(t: span<read,Node>, i: usize, out: ref<write,usize>) -> unit {
 if (i < len(t)) { let n = element(t, i); let c = read(out); if (c < usize(100000000)) { store(out, c + usize(1)); } else { return unit; }; let l = read(n@left); count(t, l, out); let r = read(n@right); count(t, r, out) } else { unit } }
fn build(t: span<write,Node>) -> unit { loop (i = usize(0)) { if (i < len(t)) { if (i < usize(100000000)) { store(element(t,i), Node{left: usize(4000000000), right: i + usize(1), value: i}); } else { unit }; continue(i + usize(1)); } else { return unit; } } }
fn main() -> unit { match try_heap_array<Node>(usize(DEPTH)) { None => { unit }, Some(h) => { loan_write(h) { |p| build(array_span(p)) }; let c = usize(0); loan_read(h) { |p| loan_write(c) { |q| count(array_span(p), usize(0), q) } }; assert(c == usize(DEPTH)); release_heap(h); unit }, }; unit }'''
src=open('parser.nl').read()
P['式を読む（2つで1段）']=src[:src.index('fn main')]+'''fn fill(t: span<write,u8>) -> unit { loop (i = usize(0)) { if (i < len(t)) { store(element(t,i), u8(40)); continue(i + usize(1)); } else { return unit; } } }
fn main() -> unit { match try_heap_array<u8>(usize(DEPTH)) { None => { unit }, Some(h) => { loan_write(h) { |p| fill(array_span(p)) }; let p = P{at:usize(0),bad:false}; let r = loan_read(h) { |s| loan_write(p) { |q| expr(array_span(s), q, usize(DEPTH)) } }; release_heap(h); unit }, }; unit }'''
P['256バイトの配列を持つ']='''fn g(a: span<write,u8>, n: usize) -> u8 { if (n < len(a)) { store(element(a, n), u8(1)); read(element(a, usize(0))) } else { u8(0) } }
fn f(n: usize) -> u8 { if (n == usize(0)) { return u8(0); } else { unit }; let d = Array<u8,256>{'''+','.join(['u8(0)']*256)+'''}; let r = f(n - usize(1)); let x = loan_write(d) { |p| g(array_span(p), n) }; if (r < u8(9)) { if (x < u8(9)) { r + x } else { r } } else { u8(0) } }
fn main() -> unit { let r = f(usize(DEPTH)); unit }'''
open('drv.c','w').write('''#include <pthread.h>
#include <stdlib.h>
#include <stdio.h>
int pank_main(void); static void*r(void*p){(void)p;pank_main();return 0;}
int main(int c,char**v){(void)c;pthread_attr_t a;pthread_attr_init(&a);if(pthread_attr_setstacksize(&a,strtoul(v[1],0,0)))return 9;pthread_t t;if(pthread_create(&t,&a,r,0))return 8;pthread_join(t,0);return 0;}
''')
def ok(name,o,stack,d):
    open('d.nl','w').write(P[name].replace('DEPTH',str(d)))
    r=subprocess.run(['/tmp/b/r1','d.nl'],capture_output=True,text=True)
    assert r.returncode==0,(name,r.stderr); open('d.c','w').write(r.stdout)
    subprocess.run(['gcc-14','-std=c17','-w',o,'-DNEWLANG_RECURSION_LIMIT=4000000000u','-Dmain=pank_main','-c','d.c','-o','d.o'],check=True)
    subprocess.run(['gcc-14','drv.c','d.o','-lpthread','-o','d'],check=True)
    return [subprocess.run(['./d',str(s)],capture_output=True).returncode==0 for s in stack]
S=[128<<10,512<<10,1<<20,8<<20]
for name in P:
    for o in('-O0','-O2'):
        lo=[0]*4; ds=[100,200,300,500,700,1000,1500,2000,3000,5000,7000,10000,15000,20000,30000,50000,100000,200000]
        for d in ds:
            for i,v in enumerate(ok(name,o,S,d)):
                if v and lo[i]==(ds[ds.index(d)-1] if d!=100 else 0): lo[i]=d
        print(name,o,lo,flush=True)
