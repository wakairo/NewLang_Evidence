# Named pairs for #2456: two-link nodes, one shared Domain unless said otherwise.
import os
OUT=os.environ.get('OUT','/tmp/s/in'); os.makedirs(OUT,exist_ok=True)
O='Option<ptr<Node>>'; NONE=O+'::None'; S=f'struct Node {{ next: {O}, prev: {O}, payload: u8 }}\n'
c=[0]
def u(): c[0]+=1; return f't{c[0]}'
some=lambda p:f'{O}::Some({p})'
def al(x,d,body,fail='',fresh=False):
    return (f'match try_allocate_one<Node>() {{ None => {{ {fail}unit }}, Some(g{x}) => {{\n'+(f'let {d} = lifetime_domain(); ' if fresh else '')+
      f'let OneBacking {{ allocation, raw }} = g{x}; let al{x} = allocation; let v{x} = into_slot<Node>(raw);\n'
      f'let p{x} = loan_read({d}) {{ |s| initialize(v{x}, Node {{ next: {NONE}, prev: {NONE}, payload: u8({x+1}) }}, s) }};\n'+body+('' if body.endswith('}, }') else 'unit ')+'}, }')
fr=lambda x,d='life': f'let e{x} = loan_exclusive_read({d}) {{ |z| destroy(p{x}, z) }}; let f{x} = erase_slot<Node>(e{x}); deallocate(al{x}, f{x});\n'
end=lambda d='life': f'finalize_domain({d});\n'
link=lambda p,v,d='life': f'let {u()} = loan_read({d}) {{ |s| let w = ref_from_ptr(write, {p}, s); replace(w@next, {v}) }};\n'
get=lambda n='l',p='p0',d='life': f'let {n} = loan_read({d}) {{ |s| let r = ref_from_ptr(read, {p}, s); read(r@next) }};\n'
fol=lambda n='x',l='l',d='life': f'let {n} = match {l} {{ None => {{ u8(0) }}, Some(q) => {{ loan_read({d}) {{ |s| let r = ref_from_ptr(read, q, s); read(r@payload) }} }}, }};\n'
is_=lambda n,v: f'assert({n} == u8({v}));\n'
def cond(k): n=u(); return f'let k{n} = loan_read(life) {{ |s| let r = ref_from_ptr(read, p0, s); read(r@payload) }};\nlet b = k{n} == u8({1 if k else 9});\n'
def w(name,body): open(f'{OUT}/{name}.nl','w').write(S+'fn main() -> unit {\n'+body+'\n}\n')
def nodes(n,body,frees=None,doms=None):
    doms=doms or {}; d=lambda i: doms.get(i,'life')
    def cl(i): return ''.join(fr(j,d(j))+(end(d(j)) if j in doms else '') for j in range(i-1,-1,-1))+end()
    def go(i):
        if i==n: return body+''.join(fr(j,d(j))+(end(d(j)) if j in doms else '') for j in range(n-1,-1,-1) if j not in (frees or ()))+end()
        return al(i,d(i),go(i+1),cl(i) if i else '',fresh=(i==0 or i in doms))
    return go(0)
arm=lambda x,mid,after='': al(x,'life',mid+fr(x)+after)+';\n'
copy=get()+'let l2 = l;\n'+link('p0',NONE)+get('l3')+fol('x','l3')
# 1: the node is born and ended in one arm of a match on a trial
two=lambda b:nodes(2,link('p0',some('p1'))+b)
w('1p_unlinked',two(arm(2,link('p0',some('p2'))+link('p0',NONE))+get()+fol()+'assert(x != u8(3));\n' if 0 else arm(2,link('p0',some('p2'))+link('p0',NONE))+get()+fol()))
w('1p_relinked_to_live',two(arm(2,link('p0',some('p2'))+link('p0',some('p1')))+get()+fol()+is_('x',2)))
w('1n_left',two(arm(2,link('p0',some('p2')))+get()+fol()))
w('1c_left_copy_only',two(arm(2,link('p0',some('p2')))+get()+'let l2 = l;\n'+link('p0',some('p1'))+get('l3')+fol('x','l3')+is_('x',2)))
w('1q_all_edges_none',nodes(1,arm(2,link('p0',some('p2'))+link('p0',NONE))+get()+fol()))
w('1q_known_none_no_join',nodes(1,get()+fol()))
# the same with an IF around the birth
for k in (1,0):
    T='TF'[1-k]; iff=lambda a,b: cond(k)+'if (b) { '+a+'unit } else { '+b+'unit };\n'
    w(f'1p_if_unlinked_{T}',two(iff(arm(2,link('p0',some('p2'))+link('p0',NONE)),'')+get()+fol()))
    w(f'1n_if_left_{T}',two(iff(arm(2,link('p0',some('p2'))),'')+get()+fol()))
    # 2: both arms pick a different live node
    pick=iff(link('p0',some('p1')),link('p0',some('p2')))
    v=2 if k else 3
    w(f'2p_field_{T}',nodes(3,pick+get()+fol()+is_('x',v)))
    w(f'2n_field_one_ended_{T}',nodes(3,pick+fr(2)+get()+fol(),(2,)))
    w(f'2c_field_one_ended_copy_{T}',nodes(3,pick+fr(2)+get()+'let l2 = l;\n'+link('p0',some('p1'))+get('l3')+fol('x','l3')+is_('x',2),(2,)))
    w(f'2n_field_other_domain_{T}',nodes(3,pick+get()+fol(),None,{2:'d2'}))
    w(f'2c_field_other_domain_copy_{T}',nodes(3,pick+get()+'let l2 = l;\n'+link('p0',some('p1'))+get('l3')+fol('x','l3')+is_('x',2),None,{2:'d2'}))
    val=cond(k)+f'let l = if (b) {{ {some("p1")} }} else {{ {some("p2")} }};\n'
    w(f'2p_value_{T}',nodes(3,val+fol()+is_('x',v)))
    w(f'2n_value_one_ended_{T}',nodes(3,val+fr(2)+fol(),(2,)))
    ptr=cond(k)+'let q = if (b) { p1 } else { p2 };\n'; rd=f'let x = loan_read(life) {{ |s| let r = ref_from_ptr(read, q, s); read(r@payload) }};\n'
    w(f'2p_ptr_{T}',nodes(3,ptr+rd+is_('x',v)))
    w(f'2n_ptr_one_ended_{T}',nodes(3,ptr+fr(2)+rd,(2,)))
    w(f'2p_some_or_none_{T}',nodes(2,iff(link('p0',some('p1')),'')+get()+fol()+is_('x',2 if k else 0)))
    w(f'2n_some_or_none_ended_{T}',nodes(2,iff(link('p0',some('p1')),'')+fr(1)+get()+fol(),(1,)))
    w(f'2p_through_joined_{T}',nodes(3,link('p1',some('p2'))+link('p2',some('p1'))+ptr+get('m','q')+fol('x','m')+is_('x',3 if k else 2)))
    w(f'2x_write_through_joined_{T}',nodes(3,ptr+link('q',some('p0'))))
    # 3: the address is used again, after a join
    re=lambda b: nodes(3,pick+fr(1)+al(3,'life',b+fr(3))+';\n'+link('p0',NONE),(1,))
    w(f'3p_new_node_{T}',re(link('p0',some('p3'))+get()+fol()+is_('x',4)))
    w(f'3n_old_link_{T}',re(get()+fol()))
    w(f'3c_old_link_copy_{T}',re(get()+'let l2 = l;\n'+link('p0',some('p3'))+get('l3')+fol('x','l3')+is_('x',4)))
    # both arms make a node: equal numbers inside CHECK, different nodes
    w(f'3n_twin_arms_{T}',nodes(1,iff(arm(2,link('p0',some('p2'))),arm(3,link('p0',some('p3'))))+al(4,'life',get()+fol()+fr(4))+';\n'))
    w(f'3p_twin_arms_{T}',nodes(1,iff(arm(2,link('p0',some('p2'))),arm(3,link('p0',some('p3'))))+al(4,'life',link('p0',some('p4'))+get()+fol()+is_('x',5)+fr(4))+';\n'))
# the number of an ended arm node is issued again for the next node
nxt=lambda b: two(arm(2,link('p0',some('p2')))+al(3,'life',b+fr(3))+';\n'+link('p0',NONE))
w('3n_number_again',nxt(get()+fol()))
w('3p_number_again',nxt(link('p0',some('p3'))+get()+fol()+is_('x',4)))
w('3c_number_again_copy',nxt(get()+'let l2 = l;\n'+link('p0',some('p3'))+get('l3')+fol('x','l3')+is_('x',4)))

one=lambda b: nodes(1,arm(2,link('p0',some('p2')))+al(3,'life',b+fr(3))+';\n'+link('p0',NONE))
w('3n_number_equal',one(get()+fol()))
w('3p_number_equal',one(link('p0',some('p3'))+get()+fol()+is_('x',4)))
w('3c_number_equal_copy',one(get()+'let l2 = l;\n'+link('p0',some('p3'))+get('l3')+fol('x','l3')+is_('x',4)))
