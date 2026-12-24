from lib import *
exec(open('t1.py').read().split("C={}")[0].split('import *')[1])
C={}
K="let k%d = loan_read(life) { |s| key(%s, s) }; assert(k%d == u32(%d));\n"
k=lambda i,n,v: K%(i,n,i,v)
fin=lambda ns: ''.join(end(n) for n in ns)+"finalize_domain(life)\n"
# conditional insert baseline: a.next = b if pick ; freeing b then following a.next is stale when pick
L="loan_read(life) { |s| link(a, Option<ptr<Node>>::Some(%s), s) }"
IFL="if (pick) { "+L%'b'+" } else { unit };\n"
FOL="let m = loan_read(life) { |s| next(%s, s) };\nlet v = match m { None => { u32(0) }, Some(t) => { loan_read(life) { |s| key(t, s) } }, };\n"
C['cond-stale']=prog('',IFL+end('b')+FOL%'a'+end('a')+"finalize_domain(life)\n")
C['cond-ok']=prog('',IFL+FOL%'a'+end('b')+end('a')+"finalize_domain(life)\n")
CUT="loan_read(life) { |s| link(a, Option<ptr<Node>>::None, s) };\n"
C['cond-cut-ok']=prog('',IFL+CUT+end('b')+FOL%'a'+end('a')+"finalize_domain(life)\n")
# correlated scalar known on the chosen path
for nm,(x,y) in {'01':('0','1'),'10':('1','0')}.items():
  J=f"let i = if (pick) {{ {L%'b'}; usize({x}) }} else {{ usize({y}) }};\n"
  C['known-assert-'+nm]=prog('',J+f"assert(i == usize({x}));\n"+"{ "+(FOL%'a')+"};\n"+CUT+end('b')+end('a')+"finalize_domain(life)\n")
  C['known-if-'+nm]=prog('',J+f"let w = if (i == usize({x})) {{ u32(5) }} else {{ u32(6) }}; let ex = if (pick) {{ u32(5) }} else {{ u32(6) }}; assert(w == ex);\n"+(FOL%'a')+"let z = if (pick) { u32(2) } else { u32(0) }; assert(v == z);\n"+CUT+end('b')+end('a')+"finalize_domain(life)\n")
  # option known
  Jo=f"let i = if (pick) {{ {L%'b'}; Option<u8>::Some(u8(1)) }} else {{ Option<u8>::None }};\n"
  C['known-opt-'+nm]=prog('',Jo+"let w = match i { None => { u32(0) }, Some(q) => { u32(2) }, };\n"+(FOL%'a')+"assert(v == w);\n"+CUT+end('b')+end('a')+"finalize_domain(life)\n")
  C['known-opt-stale'+nm]=prog('',Jo+end('b')+"let w = match i { %s, };\n"%("None => { u32(0) }, Some(q) => { let r = loan_read(life) { |s| next(a, s) }; match r { None => { u32(1) }, Some(t) => { loan_read(life) { |s| key(t, s) } }, } }")+end('a')+"finalize_domain(life)\n")
  arr=f"let ar = [u8(7), u8(8)]; "
  C['known-idx-'+nm]=prog('',J+"let ar: [u8; 2] = [u8(7), u8(8)];\nlet got = ar[i];\n"+CUT+end('b')+end('a')+"finalize_domain(life)\n")
# stale marks: more than 64 returns on one path, 64th inside an impossible arm
for total in (0,62,63,64,65):
 fns="""fn nop() -> unit { return unit; }
fn ten() -> unit { nop(); nop(); nop(); nop(); nop(); nop(); nop(); nop(); nop(); nop() }
fn odd(o: Option<u8>) -> unit { match o { None => { return unit; }, Some(q) => { nop() }, }; nop() }
fn ins(on: bool, p: ptr<Node>, q: ptr<Node>, s: ref<read,LifetimeDomain>) -> unit { if (on) { link(p, Option<ptr<Node>>::Some(q), s); return unit; } else { unit }; unit }
"""
 b="ten();\n"*(total//10)+"nop();\n"*(total%10)
 J="let i = if (pick) { "+L%'b'+"; Option<u8>::Some(u8(1)) } else { Option<u8>::None };\n"
 for z in ('odd(Option<u8>::None);\n','odd(Option<u8>::Some(u8(1)));\n','odd(i);\n',''):
  C[f'mark{total}-{z[4:20]}']=prog(fns,b+(J if 'odd(i' in z else '')+z+"loan_read(life) { |s| ins(pick, a, b, s) };\n"+end('b')+FOL%'a'+end('a')+"finalize_domain(life)\n")
 C[f'markok{total}']=prog(fns,b+"loan_read(life) { |s| ins(pick, a, b, s) };\n"+FOL%'a'+end('b')+end('a')+"finalize_domain(life)\n")
go(C)
