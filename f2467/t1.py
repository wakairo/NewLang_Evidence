from lib import *
def prog(fns,body,names='ab',pre='',tail=''):
    return N+OWN+CH+fns+"fn main() -> unit {\nlet pick = chance();\n"+nodes(names)+"let life = lifetime_domain();\n"+pre+''.join(node(n,i+1) for i,n in enumerate(names))+body+"}\n"
C={}
K="let k = loan_read(life) { |s| key(%s, s) }; assert(k == u32(%d));\n"
fin=lambda ns: ''.join(end(n) for n in ns)+"finalize_domain(life)\n"
C['pos']=prog('',K%('a',1)+fin('ab'))
# state change on return edge: root ended & slot refilled
ref="""fn refresh(on: bool, life: LifetimeDomain, n: ptr<Node>) -> LifetimeDomain {
 if (on) { let sl = loan_exclusive_read(life) { |e| destroy(n, e) }; let again = loan_read(life) { |s| initialize(sl, Node { next: Option<ptr<Node>>::None, key: u32(9) }, s) }; return life; } else { unit };
 life }
"""
C['refresh-ret']=prog(ref,"let l2 = refresh(pick, life, a);\n"+"let k = loan_read(l2) { |s| key(a, s) };\n"+end('a','l2')+end('b','l2')+"finalize_domain(l2)\n")
rev=ref.replace("if (on) {","if (on) { return life; } else { unit };\n {").replace("return life; } else { unit };\n life }","life } }")
C['refresh-tail']=prog(rev,"let l2 = refresh(pick, life, a);\n"+"let k = loan_read(l2) { |s| key(a, s) };\n"+end('a','l2')+end('b','l2')+"finalize_domain(l2)\n")
both=ref.replace("else { unit };\n life }","else { return life; } }")
C['refresh-both']=prog(both,"let l2 = refresh(pick, life, a);\n"+"let k = loan_read(l2) { |s| key(a, s) };\n"+end('a','l2')+end('b','l2')+"finalize_domain(l2)\n")
ifr=ref.replace("return life; } else { unit };\n life }","life } else { life } }")
C['refresh-if']=prog(ifr,"let l2 = refresh(pick, life, a);\n"+"let k = loan_read(l2) { |s| key(a, s) };\n"+end('a','l2')+end('b','l2')+"finalize_domain(l2)\n")
# choose which of two nodes to free, returning the other owner
sw="""struct Left { life: LifetimeDomain, o: Allocation, p: ptr<Node> }
fn drop1(on: bool, life: LifetimeDomain, p: ptr<Node>, po: Allocation, q: ptr<Node>, qo: Allocation) -> Left {
 %s }
"""
d1=lambda x,o:f"let em = loan_exclusive_read(life) {{ |e| destroy({x}, e) }}; deallocate({o}, erase_slot<Node>(em));"
R="Left { life: life, o: %s, p: %s }"
bodies={'ret':f"if (on) {{ {d1('p','po')} return {R%('qo','q')}; }} else {{ unit }}; {d1('q','qo')} {R%('po','p')}",
 'rets':f"if (on) {{ {d1('p','po')} return {R%('qo','q')}; }} else {{ {d1('q','qo')} return {R%('po','p')}; }}",
 'if':f"if (on) {{ {d1('p','po')} {R%('qo','q')} }} else {{ {d1('q','qo')} {R%('po','p')} }}"}
for n,b in bodies.items():
    rest="let Left { life, o, p } = drop1(pick, life, a, a_o, b, b_o);\n"
    enddd="let em = loan_exclusive_read(life) { |e| destroy(p, e) }; deallocate(o, erase_slot<Node>(em)); finalize_domain(life)\n"
    pre="fn"  
    for use in ('p','a','b',''):
        u=f"let k = loan_read(life) {{ |s| key({use}, s) }};\n" if use else ''
        C[f'drop1-{n}-use_{use}']=prog(sw%b, "{ "+rest+u+enddd+" }\n").replace("let Left { life, o, p } = drop1(pick, life,","let Left { life, o, p } = drop1(pick, life0,").replace("let life = lifetime_domain();","let life0 = lifetime_domain();").replace("loan_read(life) { |s| initialize","loan_read(life0) { |s| initialize")
go(C)
