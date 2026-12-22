import re,os,sys
OUT=os.environ.get('OUT','/tmp/r/in'); os.makedirs(OUT,exist_ok=True)
O='Option<ptr<Node>>'
def make(links,tag):
    S='struct Node { '+', '.join(f'{l}: {O}' for l in links)+', payload: u8 }\n'
    I=lambda k:'Node { '+', '.join(f'{l}: {O}::None' for l in links)+f', payload: u8({k}) }}'
    none=O+'::None'; some=lambda p:f'{O}::Some({p})'
    c=[0]
    def u(p='t'): c[0]+=1; return f'{p}{c[0]}'
    def al(x,d,body,onfail='unit',fresh=False):
        return (f'match try_allocate_one<Node>() {{ None => {{ {onfail} }}, Some(g{x}) => {{\n'+(f'let {d} = lifetime_domain(); ' if fresh else '')+
          f'let OneBacking {{ allocation, raw }} = g{x}; let al{x} = allocation; let v{x} = into_slot<Node>(raw);\nlet p{x} = loan_read({d}) {{ |s| initialize(v{x}, {I(x+1)}, s) }};\n'+body+' }, }')
    def fr(x,d): return f'let e{x} = loan_exclusive_read({d}) {{ |z| destroy(p{x}, z) }}; let f{x} = erase_slot<Node>(e{x}); deallocate(al{x}, f{x});\n'
    end=lambda d:f'finalize_domain({d});\n'
    def link(p,v,d='life'): return f'let {u()} = loan_read({d}) {{ |s| let w = ref_from_ptr(write, {p}, s); replace(w@next, {v}) }};\n'
    def get(p,n,d='life'): return f'let {n} = loan_read({d}) {{ |s| let r = ref_from_ptr(read, {p}, s); read(r@next) }};\n'
    def follow(l,n,d='life'): return f'let {n} = match {l} {{ None => {{ u8(0) }}, Some(q) => {{ loan_read({d}) {{ |s| let r = ref_from_ptr(read, q, s); read(r@payload) }} }}, }};\n'
    def w(name,body,helpers=''):
        open(f'{OUT}/{tag}_{name}.nl','w').write(S+helpers+'fn main() -> unit {\n'+body+'\n}\n')
    F='unit'
    one=lambda body: al(0,'life',body+fr(0,'life')+end('life')+F,fresh=True)
    def two(body,free1=True): return al(0,'life',al(1,'life',body+(fr(1,'life') if free1 else '')+fr(0,'life')+end('life')+F,fr(0,'life')+end('life')+F),fresh=True)
    # 1: one arm only frees the node (a node created in the Some arm)
    inner=lambda b:al(1,'life',b+fr(1,'life')+F)+';\n'
    w('1p_unlinked_then_follow',one(inner(link('p0',some('p1'))+link('p0',none))+get('p0','l')+follow('l','x')+'assert(x == u8(0));\n'))
    w('1p_stale_copied_only',one(inner(link('p0',some('p1')))+get('p0','l')+'let l2 = l;\n'+link('p0',none)))
    w('1n_stale_follow',one(inner(link('p0',some('p1')))+get('p0','l')+follow('l','x')))
    BB='fn pick(x: u8) -> bool { x == u8(1) }\n'
    w('1x_outer_owner_one_arm',two('let b = pick(u8(1));\nif (b) { '+fr(1,'life')+'unit } else { unit };\n',False),BB)
    w('1c_both_arms_free_then_copy',two(link('p0',some('p1'))+'let b = pick(u8(1));\nif (b) { '+fr(1,'life')+'unit } else { '+fr(1,'life')+'unit };\n'+get('p0','l')+'let l2 = l;\n',False),BB)
    w('1c_both_arms_free_then_follow',two(link('p0',some('p1'))+'let b = pick(u8(1));\nif (b) { '+fr(1,'life')+'unit } else { '+fr(1,'life')+'unit };\n'+get('p0','l')+follow('l','x'),False),BB)
    w('id_reuse',one(inner('')+al(2,'life',fr(2,'life')+F)+';\n'))
    # one pointer-shaped join without a node field
    # 2: arms choose different nodes (b is unknown: it comes from a trial)
    three=lambda body,tail:al(0,'life',al(1,'life',al(2,'life',body+tail,fr(1,'life')+fr(0,'life')+end('life')+F),fr(0,'life')+end('life')+F),fresh=True)
    T3=fr(2,'life')+fr(1,'life')+fr(0,'life')+end('life')+F
    B='fn pick(x: u8) -> bool { x == u8(1) }\n'
    ch=lambda a,b:'let b = pick(u8(1));\nif (b) { '+link('p0',a)+'unit } else { '+link('p0',b)+'unit };\n'
    w('2p_both_alive',three(ch(some('p1'),some('p2'))+get('p0','l')+follow('l','x'),T3),B)
    w('2p_same_node',three(ch(some('p1'),some('p1'))+get('p0','l')+follow('l','x')+'assert(x == u8(2));\n',T3),B)
    w('2n_one_freed',three(ch(some('p1'),some('p2'))+fr(2,'life')+get('p0','l')+follow('l','x'),fr(1,'life')+fr(0,'life')+end('life')+F),B)
    w('2p_value_result',three('let b = pick(u8(1));\nlet l = if (b) { '+some('p1')+' } else { '+some('p2')+' };\n'+follow('l','x'),T3),B)
    w('2p_ptr_result',three('let b = pick(u8(1));\nlet q = if (b) { p1 } else { p2 };\nlet x = loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) };\n',T3),B)
    w('2n_other_domain',al(0,'life',al(1,'d1',al(2,'life',ch(some('p1'),some('p2'))+get('p0','l')+follow('l','x')+fr(2,'life')+fr(1,'d1')+end('d1')+fr(0,'life')+end('life')+F,fr(1,'d1')+end('d1')+fr(0,'life')+end('life')+F),fr(0,'life')+end('life')+F,fresh=True),fresh=True),B)
    # 3: address reuse
    reuse=lambda mid:al(0,'life',al(1,'life',link('p0',some('p1'))+fr(1,'life')+al(2,'life',mid+fr(2,'life')+fr(0,'life')+end('life')+F,fr(0,'life')+end('life')+F),fr(0,'life')+end('life')+F),fresh=True)
    w('3p_relinked',reuse(link('p0',some('p2'))+get('p0','l')+follow('l','x')+'assert(x == u8(3));\n'))
    w('3n_old_link',reuse(get('p0','l')+follow('l','x')))
    w('3n_after_join',one(inner(link('p0',some('p1')))+al(2,'life',get('p0','l')+follow('l','x')+fr(2,'life')+F)+';\n'))
    # 4: value outlives target and its Domain
    dom=lambda mid:al(0,'life',al(1,'d1',link('p0',some('p1'))+mid+fr(0,'life')+end('life')+F,fr(0,'life')+end('life')+F,fresh=True),fresh=True)
    w('4p_follow_before_end',dom(get('p0','l')+follow('l','x','d1')+'assert(x == u8(2));\n'+fr(1,'d1')+end('d1')))
    w('4p_copy_after_end',dom(fr(1,'d1')+end('d1')+get('p0','l')+'let l2 = l;\n'+link('p0',none)))
    w('4n_follow_after_end',dom(fr(1,'d1')+end('d1')+get('p0','l')+follow('l','x')))
    w('4n_wrong_domain',dom(get('p0','l')+follow('l','x','life')+fr(1,'d1')+end('d1')))
    # 5: update through another function
    H=f'fn set(w: ref<write, Node>, v: {O}) -> {O} {{ replace(w@next, v) }}\n'
    call=lambda p,v:f'let {u()} = loan_read(life) {{ |s| let w = ref_from_ptr(write, {p}, s); set(w, {v}) }};\n'
    w('5p_helper_then_follow',two(call('p0',some('p1'))+get('p0','l')+follow('l','x')+'assert(x == u8(2));\n'),H)
    w('5n_helper_then_freed',two(call('p0',some('p1'))+fr(1,'life')+get('p0','l')+follow('l','x'),False),H)
    w('5p_direct_then_follow',two(link('p0',some('p1'))+get('p0','l')+follow('l','x')+'assert(x == u8(2));\n'))
    w('5n_direct_then_freed',two(link('p0',some('p1'))+fr(1,'life')+get('p0','l')+follow('l','x'),False))
    HB='fn bump(w: ref<write, u8>) -> u8 { replace(w, u8(9)) }\n'
make(['next'],'L1'); make(['next','prev'],'L2')
