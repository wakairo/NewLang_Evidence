# fact kind x carrier
O='/tmp/p/y'
A='Array<u8,8>{'+', '.join(f'u8({i+1})' for i in range(8))+'}'
def w(n,pre,body,use,kind):
    # body binds X; `use` reads with X
    s=pre+f'fn f(a: ref<read,Array<u8,8>>, off: usize, i: usize, c: bool) -> u8 {{\n let s = array_span(a);\n if (off <= usize(8)) {{\n  {body}\n  {use}\n }} else {{ u8(0) }}\n}}\nfn main() -> unit {{ let a = {A}; let x = loan_read(a) {{ |r| f(r, usize(2), usize(3), true) }}; assert(x == u8(6)); unit }}\n'
    open(f'{O}/{n}_{kind}.nl','w').write(s)
Z='{ u8(0) }'
facts={
 # name: (type, expression making the value, code using X, parameter list for helper version, args)
 'room':('usize','usize(8) - off','if (i OP X) { read(element(s, off + i)) } else '+Z,'<','<='),
 'sum':('usize','off + i','if (X OP usize(8)) { read(element(s, X)) } else '+Z,'<','<='),
 'bound':('usize','i','read(element(s, X + usize(ADD)))','2','3'),
 'count':('usize','usize(8) - off','let q = subspan(s, off, X); if (i OP len(q)) { read(element(q, i)) } else '+Z,'<','<='),
}
for fn,(t,e,use,g,b) in facts.items():
  for kind,op in (('ok',g),('BAD',b)):
    u=use.replace('OP',op).replace('ADD',op)
    pre0={'room':'','count':'','sum':'if (i < usize(8)) {','bound':'if (i <= usize(5)) {'}[fn]
    end=' } else '+Z if pre0 else ''
    guard={'room':'off <= usize(8)','count':'off <= usize(8)','sum':'off <= usize(8)','bound':'i <= usize(5)'}[fn]
    mk=lambda wrap,els:f'if ({guard}) {{ {wrap(e) if fn!="sum" else "if (i < usize(8)) { "+wrap(e)+" } else { "+els+" }"} }} else {{ {els} }}'
    U=lambda x:u.replace('X',x)
    P='off: usize, i: usize'
    def put(c,pre,body,x,close=''): w(f'{fn}_{c}',pre,pre0+' '+body,U(x)+close+end,kind)
    put('let','',f'let v = {e};','v')
    put('place','',f'let v = {e}; let w = read(v);' if False else f'let v = {e}; let w = loan_read(v) {{ |p| read(p) }};','w')
    put('field','struct B { v: usize, z: u8 }\n',f'let b = B {{ v: {e}, z: u8(1) }}; let B {{ v, z }} = b;','v')
    put('fieldref','struct B { v: usize, z: u8 }\n',f'let b = B {{ v: {e}, z: u8(1) }}; let v = loan_read(b) {{ |p| read(p@v) }};','v')
    put('fnret',f'fn mk({P}) -> usize {{ {mk(lambda x:x,"usize(0)")} }}\n','let v = mk(off, i);','v')
    put('fnargs',f'fn id(v: usize) -> usize {{ v }}\n',f'let v = id({e});','v')
    put('ifsame','',f'let v = if (c) {{ {e} }} else {{ {e} }};','v')
    put('ifother','',f'let v = if (c) {{ {e} }} else {{ usize(0) }};','v')
    put('opt','',f'let o = if (c) {{ Option<usize>::Some({e}) }} else {{ Option<usize>::None }}; match o {{ None => {Z}, Some(v) => {{','v',' }, }')
    put('optdirect','',f'let o = Option<usize>::Some({e}); match o {{ None => {Z}, Some(v) => {{','v',' }, }')
    put('optfn',f'fn mk({P}) -> Option<usize> {{ {mk(lambda x:"Option<usize>::Some("+x+")","Option<usize>::None")} }}\n','match mk(off, i) { None => '+Z+', Some(v) => {','v',' }, }')
    put('loopbreak','',f'let v = loop (j = usize(0)) {{ if (j < usize(2)) {{ continue(j + usize(1)); }} else {{ break {e}; }} }};','v')
    put('afterif','',f'let v = {e}; let z = if (c) {{ u8(1) }} else {{ u8(2) }};','v')
