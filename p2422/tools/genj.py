"""Pairs for the common join: the same arms under IF, value MATCH and borrowed MATCH."""
import os
D='/tmp/w/j/'
G="let OneBacking { allocation, raw } = g;"
REL="deallocate(allocation, raw);"
def heap(body): return "match try_allocate_one<u8>() { None => { u8(0) }, Some(g) => { "+body+" }, }"
def typed(body): return heap(G+" let e = into_slot<u8>(raw); let life = lifetime_domain(); let p = loan_read(life) { |s| initialize(e, u8(2), s) }; "+body)
END="let k = loan_exclusive_read(life) { |z| destroy(p, z) }; let f = erase_slot<u8>(k); finalize_domain(life); deallocate(allocation, f);"
WU="w: ref<write,u8>"
def ck(ty,init,args,post): return ty,init,args,post
# name: (params, call-args setup per arm, body with @, arms, expected results per arm, main check)
P={}
def add(n,params,body,arms,want,res='u8',pre='',arg='',post='',decl=''): P[n]=(params,body,arms,want,res,pre,arg,post,decl)
add('split','',heap(G+' @'),[REL+' u8(1)',REL+' u8(2)',REL+' u8(3)'],[1,2,3])
add('whole','',heap('@'),[G+REL+' u8(1)',G+REL+' u8(2)',G+REL+' u8(3)'],[1,2,3])
add('mixsplit','',heap(G+' let y = @; y'),[REL+' u8(1)','let r2 = raw; deallocate(allocation, r2); u8(2)',REL+' u8(3)'],[1,2,3])
add('typed','',typed('@'),[END+' u8(1)',END+' u8(2)',END+' u8(3)'],[1,2,3])
add('typed-unit','',typed('@; u8(4)'),[END+' unit',END+' unit',END+' unit'],[4,4,4])
add('typed-write','',typed('@; let seen = loan_read(life) { |s| read(ref_from_ptr(read, p, s)) }; '+END+' seen'),
  ['loan_read(life) { |s| store(ref_from_ptr(write, p, s), u8(7)) }; unit','unit','unit'],[7,2,2])
add('typed-write-all','',typed('@; let seen = loan_read(life) { |s| read(ref_from_ptr(read, p, s)) }; '+END+' seen'),
  ['loan_read(life) { |s| store(ref_from_ptr(write, p, s), u8(7)) }; unit','loan_read(life) { |s| store(ref_from_ptr(write, p, s), u8(8)) }; unit','loan_read(life) { |s| store(ref_from_ptr(write, p, s), u8(9)) }; unit'],[7,8,9])
add('ret-one','',heap(G+' let y = @; y'),[REL+' return u8(1);',REL+' u8(2)',REL+' u8(3)'],[1,2,3])
add('ret-two','',heap(G+' let y = @; y'),[REL+' return u8(1);',REL+' u8(2)',REL+' return u8(3);'],[1,2,3])
add('ret-keep','',heap(G+' let y = @; '+REL+' y'),[REL+' return u8(1);','u8(2)','u8(3)'],[1,2,3])
add('ret-all','',heap(G+' @'),[REL+' return u8(1);',REL+' return u8(2);',REL+' return u8(3);'],[1,2,3])
add('ret-unit',WU,heap(G+' '+REL+' @').replace('u8(0)','unit',1),['return unit;','unit','return unit;'],None,'unit','let x = u8(1);','x','x',[1,1,1])
add('scalar',WU,'@; read(w)',['store(w, u8(5)); unit','unit','unit'],[5,1,1],'u8','let x = u8(1);','x','x',[5,1,1])
add('scalar-all',WU,'@; read(w)',['store(w, u8(5)); unit','store(w, u8(6)); unit','store(w, u8(7)); unit'],[5,6,7],'u8','let x = u8(1);','x','x',[5,6,7])
add('two-roots',WU+', v: ref<write,u8>','@; if (read(v) == u8(6)) { u8(7) } else { read(w) }',['store(w, u8(5)); unit','store(v, u8(6)); unit','unit'],[5,7,1],'u8','let x = u8(1); let z = u8(2);','x,z','x',[5,1,1])
add('local','','let q = u8(1); @; q',['loan_write(q) { |t| store(t, u8(5)) }; unit','unit','loan_write(q) { |t| store(t, u8(9)) }; unit'],[5,1,9])
add('local-heap','',heap(G+' let q = u8(1); @; '+REL+' q'),['loan_write(q) { |t| store(t, u8(5)) }; unit','unit','loan_write(q) { |t| store(t, u8(9)) }; unit'],[5,1,9])
add('local-heap-rel','',heap(G+' let q = u8(1); @; q'),['loan_write(q) { |t| store(t, u8(5)) }; '+REL+' unit',REL+' unit',REL+' unit'],[5,1,1])
add('field',"w: ref<write,P>",'@; let q = read(w); if (q@v == u8(5)) { q@n } else { u8(3) }',['store(w@v, u8(5)); unit','unit','unit'],[2,3,3],'u8','let x = P { v: u8(1), n: u8(2) };','x','x@n',[2,2,2])
add('struct',"w: ref<write,P>",'@; let q = read(w); if (q@v == u8(5)) { q@n } else { u8(3) }',['store(w, P { v: u8(5), n: u8(6) }); unit','unit','unit'],[6,3,3],'u8','let x = P { v: u8(1), n: u8(2) };','x','x@n',[6,2,2])
add('struct-local',"",'let q = P { v: u8(1), n: u8(2) }; @; if (q@v == u8(5)) { q@n } else { if (q@n == u8(9)) { u8(9) } else { u8(3) } }',['loan_write(q) { |t| store(t, P { v: u8(5), n: u8(6) }) }; unit','loan_write(q@n) { |t| store(t, u8(9)) }; unit','unit'],[6,9,3])
add('sum-local',"",'let q = S::V(u8(1)); @; match q { N => { u8(0) }, V(p) => { p } }',['loan_write(q) { |t| store(t, S::V(u8(5))) }; unit','loan_write(q) { |t| store(t, S::N) }; unit','unit'],[5,0,1])
add('sum-arg',"w: ref<write,S>",'@; match w { N => { u8(0) }, V(p) => { read(p) } }',['store(w, S::V(u8(5))); unit','store(w, S::N); unit','unit'],[5,0,1],'u8','let x = S::V(u8(1));','x','match x { N => { u8(0) }, V(p) => { p } }',[5,0,1])
add('array-local',"",'let q = Array<u8,3>{u8(1), u8(2), u8(3)}; @; loan_read(q) { |t| read(element(array_span(t), usize(1))) }',['loan_write(q) { |t| store(element(array_span(t), usize(1)), u8(5)) }; unit','unit','unit'],[5,2,2])
add('resource-in-arm','','let y = @; y',[heap(G+REL+' u8(1)'),'u8(2)','u8(3)'],[1,2,3])
add('value-write',"w: ref<write,u8>",'let y = @; assert(y == u8(1) || y == u8(2) || y == u8(3)); read(w)',['store(w, u8(5)); u8(1)','u8(2)','store(w, u8(6)); u8(3)'],[5,1,6],'u8','let x = u8(1);','x','x',[5,1,6])
L="loop (i = u8(0)) { if (i < u8(3)) { %s } else { break i; } }"
add('loop-exit','',L%'@',['return u8(9);','continue(i + u8(1));','break u8(7);'],[9,3,7])
add('loop-normal','',L%'let y = @; let z = i + u8(1); if (y == u8(1)) { break y; } else { continue(z); }',['u8(1)','u8(2)','u8(3)'],[1,3,3])
add('loop-local','',L%'let q = u8(1); @; if (q == u8(5)) { break q; } else { continue(i + u8(1)); }',['loan_write(q) { |t| store(t, u8(5)) }; unit','unit','unit'],[5,3,3])
add('loop-mixed','',L%'let y = @; continue(i + u8(1));',['return u8(9);','unit','break u8(7);'],[9,3,7])
add('loop-write','w: ref<write,u8>',L%'@; continue(i + u8(1));',['store(w, u8(5)); unit','unit','unit'],[3,3,3],'u8','let x = u8(1);','x','x',[5,1,1])
add('nested','','let y = if (c) { @ } else { u8(2) }; y',['u8(1)','u8(2)','u8(3)'],[1,2,2])
add('payload-res','',heap(G+' let y = @; y'),[REL+' let t = '+heap(G+REL+' u8(1)')+'; t',REL+' u8(2)',REL+' u8(3)'],[1,2,3])
add('two-res','',heap('let OneBacking { allocation, raw } = g; let h = u8(1); let y = @; assert(h == u8(1)); y'),['let a2 = allocation; deallocate(a2, raw); u8(1)','let r2 = raw; deallocate(allocation, r2); u8(2)',REL+' u8(3)'],[1,2,3])
NEG={
 'neg-one':('',heap(G+' @'),[REL+' u8(1)','u8(2)',REL+' u8(3)']),
 'neg-all':('',heap(G+' @'),['u8(1)','u8(2)','u8(3)']),
 'neg-half':('',heap(G+' @'),[REL+' u8(1)','let r2 = raw; u8(2)',REL+' u8(3)']),
 'neg-ret':('',heap(G+' @'),['return u8(1);',REL+' u8(2)',REL+' u8(3)']),
 'neg-after':('',heap(G+' let y = @; '+REL+' y'),[REL+' u8(1)',REL+' u8(2)',REL+' u8(3)']),
 'neg-after-one':('',heap(G+' let y = @; '+REL+' y'),[REL+' u8(1)','u8(2)','u8(3)']),
 'neg-whole-one':('',heap('@'),[G+REL+' u8(1)','u8(2)',G+REL+' u8(3)']),
 'neg-typed-one':('',typed('@'),[END+' u8(1)','u8(2)',END+' u8(3)']),
 'neg-typed-half':('',typed('@'),[END+' u8(1)',"let k = loan_exclusive_read(life) { |z| destroy(p, z) }; let f = erase_slot<u8>(k); deallocate(allocation, f); u8(2)",END+' u8(3)']),
}
T="sum K { A, B }\nsum K3 { A3, B3, C3 }\nsum S { N, V(u8) }\nstruct P { v: u8, n: u8 }\n"
def choice(form,n,arms):
    if form=='if': return "if (c) { %s } else { %s }"%tuple(arms) if n==2 else "if (c) { %s } else { if (d) { %s } else { %s } }"%tuple(arms)
    vs=['A','B'] if n==2 else ['A3','B3','C3']
    return "match s { "+' '.join(f"{v} => {{ {a} }}," for v,a in zip(vs,arms))+" }"
def prog(params,body,arms,res,form,n,pre='',arg='',post='',postw=None,want=None):
    K='K' if n==2 else 'K3'; vs=[K+'::'+v for v in (['A','B'] if n==2 else ['A3','B3','C3'])]
    s=f"r: ref<read,{K}>" if form=='ref' else f"s: {K}"
    ps=', '.join(x for x in (params,"c: bool, d: bool",s) if x)
    b=body.replace('@',choice(form,n,arms[:n]).replace('match s','match r' if form=='ref' else 'match s'),1) if '@' in body else body
    t=T+f"fn run({ps}) -> {res} {{ {b} }}\nfn main() -> unit {{\n"
    for i,v in enumerate(vs):
        names=[a for a in arg.split(',') if a]; L=pre
        for a in names: L=L.replace(f"let {a} =",f"let {a}{i} =")
        c='true' if i==0 else 'false'; d='true' if i==1 else 'false'
        call=', '.join([f"w{j}" for j in range(len(names))]+[c,d,'r' if form=='ref' else v]); call=f"run({call})"
        if form=='ref': L+=f" let s{i} = {v};"; call=f"loan_read(s{i}) {{ |r| {call} }}"
        for j,a in enumerate(names): call=f"loan_write({a}{i}) {{ |w{j}| {call} }}"
        t+=f"  {L} "+(f"let a{i} = {call}; assert(a{i} == u8({want[i]}));" if want else f"{call};")
        if post:
            q=post
            for a in names: q=__import__('re').sub(rf"\b{a}\b(?!\s*:)",f"{a}{i}",q)
            t+=f" let q{i} = {q}; assert(q{i} == u8({postw[i]}));"
        t+="\n"
    return t+"  unit\n}\n"
if __name__=='__main__':
    for f in os.listdir(D): os.unlink(D+f)
    for n,(params,body,arms,want,res,pre,arg,post,postw) in P.items():
        body=body.replace('q@v','q#v').replace('q@n','q#n')
        for k in (2,3):
            for form in ('if','val','ref'):
                open(f"{D}{n}-{k}-{form}.nl",'w').write(prog(params,body,arms,res,form,k,pre,arg,post,postw,want).replace('q#','q@'))
    for n,(params,body,arms) in NEG.items():
        for k in (2,3):
            for form in ('if','val','ref'):
                open(f"{D}{n}-{k}-{form}.nl",'w').write(prog(params,body,arms,'u8',form,k))
