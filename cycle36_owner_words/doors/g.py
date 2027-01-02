import re,subprocess,sys,os,json
sys.argv=['x','/home/user/build/brk/newlangc','gcc']
src=open('/home/user/onext/tests/p2596/owner_words.py').read()
pre=src[:src.index('told =')] if 'told =' in src else src[:src.index('\nPROGRAMS')]
ns={'__file__':'/home/user/onext/tests/p2596/owner_words.py'}
exec(pre,ns)
g=ns
F=g.get('FUNCTIONS') or g['TYPES']+"\n".join(w[0] for w in g['WORDS'])+"\n"
MK=g['MAKE'];DO=g['DOMAIN'];TAKE=g['TAKE'];END=g['END'];NEW=g['NEW'];NONE=g['NONE']
def two(x,y,l="None"):
    return "{ let t = two(%s, %s); return t; }"%(x,y)
EX=F+"""
fn swap2(g: OneBacking, h: OneBacking) -> Two { let t = two(h, g); let Two { r, q, a, b, d } = t; Two { r: r, q: q, a: b, b: a, d: d } }
fn linked(g: OneBacking, c: bool) -> Own { if (c) { return own(g, u8(1)); } else { unit }; own_linked(g, u8(1)) }
"""
EI='fn either(g: OneBacking, h: OneBacking, c: bool) -> Two { if (c) { return two(g, h); } else { unit }; swap2(g, h) }\n'
EI2=EI.replace("either","either").replace("if (c) { return two(g, h); } else { unit }; swap2(g, h)","if (c) { return two(g, h); } else { return swap2(g, h); }")
EI3=EI.replace("if (c) { return two(g, h); } else { unit }; swap2(g, h)","if (c) { two(g, h) } else { swap2(g, h) }")
FREE2="let Two { r, q, a, b, d } = t; let %s = loan_exclusive_read(d) { |w| destroy(r, w) }; let %s = loan_exclusive_read(d) { |w| destroy(q, w) }; deallocate(a, erase_slot<N>(x)); deallocate(b, erase_slot<N>(y)); finalize_domain(d)"
def alloc2(b): return "match try_allocate_one<N>() { None => { unit }, Some(g) => { match try_allocate_one<N>() { None => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw) }, Some(h) => { "+b+" }, } }, }"
def alloc1(b): return "match try_allocate_one<N>() { None => { unit }, Some(g) => { "+b+" }, }"
LOOK="let Own { r: w0, a: a0, d: d0, n: n0 } = o; let n = loan_read(d0) { |t| let w = ref_from_ptr(read, w0, t); match load(w@next) { None => { u8(0) }, Some(p) => { %s }, } }; close(Own { r: w0, a: a0, d: d0, n: n0 })"
P={
 'either_xy':(EX+EI,alloc2("let t = either(g, h, %s); "+FREE2%('y','x'))),
 'either_yx':(EX+EI,alloc2("let t = either(g, h, %s); "+FREE2%('x','y'))),
 'either2':(EX+EI2,alloc2('let t = either(g, h, %s); '+FREE2%('y','x'))),
 'either3':(EX+EI3,alloc2('let t = either(g, h, %s); '+FREE2%('y','x'))),
 'linked':(EX,alloc1("let o = linked(g, %s); "+LOOK%"u8(0) - u8(1)")),
 'linked_ok':(EX,alloc1("let o = linked(g, %s); "+LOOK%"u8(1)")),
 'remade':(EX+'''fn remade(o: Own, c: bool) -> Own { if (c) { again(o) } else { o } }
''',alloc1("let o = remade(own(g, u8(1)), %s); close(o)")),
}
def run(t,f,env):
    open('p.nl','w').write(t); r=subprocess.run(['/home/user/build/brk/newlangc',f,'p.nl'],capture_output=True,text=True,env={**os.environ,**env}); return r
for n,(f,b) in P.items():
    t=f+"fn flip(v: u8) -> bool { v == u8(1) }\nfn main() -> unit { "+b%"flip(u8(0))"+" }\n"
    o=[]
    for d in ('0','60','61','63','64','65','66'):
        r=run(t,'--check',{'NEWLANG_PREMISE_WITHOUT':d}); o.append(d+':'+('OK' if r.returncode==0 else re.sub(r'\s+',' ',r.stderr)[:170 if d=='0' else 25]))
    if r.returncode: l=r.stderr.split(':')[1]; print(l, t.split(chr(10))[int(l)-1][:150])
    print(n,*o,sep='\n  ')
