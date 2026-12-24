from lib import *
exec(open('t3.py').read().split("for total")[0].replace("from lib import *",""))
C={}
EN="finalize_domain(life)\n"; SG="(on: bool, o: Option<u8>, p: ptr<Node>, q: ptr<Node>, s: ref<read,LifetimeDomain>) -> unit "
W="link(p, Option<ptr<Node>>::Some(q), s);"
LR=lambda b:f"loop (i = u8(0)) {{ if (i < u8(2)) {{ {b} continue(i + u8(1)); }} else {{ break unit; }} }};"
B={
 'loopret-in-real-arm':f"{{ match o {{ None => {{ {LR(f'if (on) {{ {W} return unit; }} else {{ unit }};')} return unit; }}, Some(z) => {{ unit }}, }}; unit }}",
 'ret-real-arm-tail-odd':f"{{ match o {{ None => {{ if (on) {{ {W} return unit; }} else {{ return unit; }} }}, Some(z) => {{ nop() }}, }}; nop() }}",
 'imp-loop-then-real':f"{{ match o {{ Some(z) => {{ {LR('nop();')} return unit; }}, None => {{ unit }}, }}; if (on) {{ {W} return unit; }} else {{ unit }}; unit }}",
 'imp-nested-call':f"{{ match o {{ Some(z) => {{ g0(on, Option<u8>::None, p, q, s) }}, None => {{ g0(on, Option<u8>::Some(u8(1)), p, q, s); return unit; }}, }}; unit }}",
 'imp-then-more':f"{{ match o {{ Some(z) => {{ unit }}, None => {{ if (on) {{ {W} }} else {{ unit }}; return unit; }}, }}; if (on) {{ unit }} else {{ return unit; }}; {W.replace('Some(q)','None') if 0 else 'unit'} }}",
 'loop-call':f"{{ {LR('g1(on, o, p, q, s);')} unit }}",
 'match-in-if':f"{{ if (on) {{ match o {{ Some(z) => {{ return unit; }}, None => {{ {W} unit }}, }} }} else {{ match o {{ None => {{ return unit; }}, Some(z) => {{ nop() }}, }} }}; nop() }}",
 'alloc-arm':f"{{ match try_allocate_one<u8>() {{ None => {{ return unit; }}, Some(g) => {{ let OneBacking {{ allocation, raw }} = g; deallocate(allocation, raw); if (on) {{ {W} return unit; }} else {{ unit }}; }}, }}; unit }}",
}
H="fn g0"+SG+f"{{ match o {{ None => {{ return unit; }}, Some(z) => {{ if (on) {{ {W} return unit; }} else {{ unit }} }}, }}; unit }}\nfn g1"+SG+f"{{ match o {{ Some(z) => {{ nop() }}, None => {{ if (on) {{ {W} return unit; }} else {{ unit }}; return unit; }}, }}; unit }}\n"
CUT="loan_read(life) { |s| link(a, Option<ptr<Node>>::None, s) };\n"
for n,b in B.items():
  for rep in (1,2):
    call="loan_read(life) { |s| tt(pick, Option<u8>::None, a, b, s) };\n"
    C[f'{n}-{rep}-bad']=prog(fns+H+"fn tt"+SG+b+"\n",call*rep+end('b')+FOL%'a'+"assert(v == u32(0));\n"+end('a')+EN)
    C[f'{n}-{rep}-ok']=prog(fns+H+"fn tt"+SG+b+"\n",call*rep+CUT+end('b')+FOL%'a'+"assert(v == u32(0));\n"+end('a')+EN)
if __name__=='__main__': go(C)
