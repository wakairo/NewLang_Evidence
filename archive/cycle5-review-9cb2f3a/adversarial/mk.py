import subprocess,sys,os
S='struct Node { p: u8, q: u8 }\n'
OP='Option<ptr<Node>>'
def alloc(k,some,none='unit',dom=True,life=None,val='u8(1)'):
    l=life or f'life{k}'
    d=f'let {l} = lifetime_domain(); ' if dom else ''
    return (f'match try_allocate_one<Node>() {{ None => {{ {none} }}, Some(g{k}) => {{ {d}let OneBacking {{ allocation, raw }} = g{k}; let al{k} = allocation; '
      f'let v{k} = into_slot<Node>(raw); let p{k} = loan_read({l}) {{ |s| initialize(v{k}, Node {{ p: {val}, q: u8(2) }}, s) }}; {some} }}, }}')
def free(k,life=None,fin=True):
    l=life or f'life{k}'
    return f'let e{k} = loan_exclusive_read({l}) {{ |z| destroy(p{k}, z) }}; let f{k} = erase_slot<Node>(e{k}); deallocate(al{k}, f{k}); '+(f'finalize_domain({l}); ' if fin else '')
def rd(p,l,f='p'): return f'loan_read({l}) {{ |s| let r = ref_from_ptr(read, {p}, s); read(r@{f}) }}'
def wr(p,l,v,f='p'): return f'loan_read({l}) {{ |s| let w = ref_from_ptr(write, {p}, s); store(w@{f}, {v}) }}; '
def loop(b,n='n',e='break unit;'): return f'loop (i = usize(0)) {{ if (i < {n}) {{ {b} continue(i + usize(1)); }} else {{ {e} }} }}'
def F(b,ret='unit',args='n: usize'): return f'fn f({args}) -> {ret} {{ {b} }}\n'
M='fn main() -> unit { f(usize(3)); unit }\n'
neg={}; pos={}
# 1 pointer kept in an outer variable over iterations
neg['ptr-outer-var']=S+F(f'let last = {OP}::None; '+loop(alloc(0,f'match last {{ None => {{ unit }}, Some(q) => {{ let x = {rd("q","life0")}; unit }}, }}; loan_write(last) {{ |r| store(r, {OP}::Some(p0)) }}; {free(0)}unit')+';'))+M
# 1b shared outer Domain: same numbers, same Domain, next iteration's node
neg['ptr-outer-var-shared']=S+F(f'let life = lifetime_domain(); let last = {OP}::None; '+loop(alloc(0,f'match last {{ None => {{ unit }}, Some(q) => {{ let x = {rd("q","life")}; unit }}, }}; loan_write(last) {{ |r| store(r, {OP}::Some(p0)) }}; {free(0,"life",False)}unit',dom=False,life='life')+';')+'; finalize_domain(life); unit')+M
pos['shared-domain-over-loop']=S+F('let life = lifetime_domain(); '+loop(alloc(0,f'let x = {rd("p0","life")}; assert(x == u8(1)); {free(0,"life",False)}unit',dom=False,life='life')+';')+'; finalize_domain(life); unit')+M
# 2 pointer leaves the arm, then another arm makes a node with the same number
neg['ptr-out-of-arm']=S+F(f'let life = lifetime_domain(); let q = '+alloc(0,f'{free(0,"life",False)}{OP}::Some(p0)',f'{OP}::None',dom=False,life='life')+'; '+alloc(1,f'match q {{ None => {{ unit }}, Some(z) => {{ let x = {rd("z","life")}; unit }}, }}; {free(1,"life",False)}unit',dom=False,life='life')+'; finalize_domain(life); unit')+M
neg['ptr-out-of-arm-write']=neg['ptr-out-of-arm'].replace('ref_from_ptr(read, z','ref_from_ptr(write, z')
neg['ptr-out-of-arm-destroy']=S+F(f'let life = lifetime_domain(); let q = '+alloc(0,f'{free(0,"life",False)}{OP}::Some(p0)',f'{OP}::None',dom=False,life='life')+'; '+alloc(1,f'match q {{ None => {{ {free(1,"life",False)}unit }}, Some(z) => {{ let e1 = loan_exclusive_read(life) {{ |y| destroy(z, y) }}; let f1 = erase_slot<Node>(e1); deallocate(al1, f1); unit }}, }}',dom=False,life='life')+'; finalize_domain(life); unit')+M
pos['ptr-out-of-arm-copy']=S+F(f'let life = lifetime_domain(); let q = '+alloc(0,f'{free(0,"life",False)}{OP}::Some(p0)',f'{OP}::None',dom=False,life='life')+'; let q2 = q; finalize_domain(life); unit')+M
# 3 pointer returned from a function
neg['ptr-returned']=S+f'fn h(life: ref<read, LifetimeDomain>) -> {OP} {{ '+alloc(0,f'{free(0)}{OP}::Some(p0)',f'{OP}::None')+' }\n'+F(f'let life = lifetime_domain(); let q = loan_read(life) {{ |s| h(s) }}; '+alloc(1,f'match q {{ None => {{ unit }}, Some(z) => {{ let x = {rd("z","life1")}; unit }}, }}; {free(1)}unit')+'; finalize_domain(life); unit')+M
neg['ptr-returned-plain']=S+f'fn h() -> {OP} {{ '+alloc(0,f'{free(0)}{OP}::Some(p0)',f'{OP}::None')+' }\n'+F(f'let q = h(); '+alloc(1,f'match q {{ None => {{ unit }}, Some(z) => {{ let x = {rd("z","life1")}; unit }}, }}; {free(1)}unit'))+M
# 4 outer resource ended inside a loop
neg['outer-freed-in-loop']=S+F(alloc(0,loop(free(0))+'; unit'))+M
neg['outer-freed-in-loop-if']=S+F(alloc(0,loop(f'if (i == usize(0)) {{ {free(0)}unit }} else {{ unit }};')+'; unit'))+M
neg['outer-domain-finalized-in-loop']=S+F('let life = lifetime_domain(); '+loop('finalize_domain(life);')+'; unit')+M
neg['outer-freed-then-break-only']=S+F(alloc(0,loop('unit;',e=f'{free(0)}break unit;')+f'; let x = {rd("p0","life0")}; unit'))+M
neg['outer-domain-freed-break']=S+F(alloc(0,loop(f'if (i == usize(1)) {{ {free(0)}break unit; }} else {{ unit }};')+f'; {free(0)}unit'))+M
pos['outer-freed-on-break']=S+F(alloc(0,loop('unit;',e=f'{free(0)}break unit;')+'; unit'))+M
# 5 heap facts over iterations
neg['heap-fact-loop']=S+F(alloc(0,loop(f'let x = {rd("p0","life0")}; let y = u8(9) / x; {wr("p0","life0","u8(0)")}')+f'; {free(0)}unit'))+M
neg['heap-fact-after-loop']=S+F(alloc(0,loop(wr("p0","life0","u8(0)"))+f'; let x = {rd("p0","life0")}; let y = u8(9) / x; {free(0)}unit'))+M
pos['heap-other-field-after-loop']=S+F(alloc(0,loop(wr("p0","life0","u8(0)"))+f'; let x = {rd("p0","life0","q")}; let y = u8(9) / x; assert(y == u8(4)); {free(0)}unit'))+M
pos['heap-sum-loop']=S+F(alloc(0,loop(f'let x = {rd("p0","life0")}; if (x < u8(200)) {{ {wr("p0","life0","x + u8(1)")}unit }} else {{ unit }};')+f'; let x = {rd("p0","life0")}; assert(x == u8(4)); {free(0)}unit'))+M
neg['heap-fact-if']=S+F(alloc(0,f'if (n == usize(3)) {{ {wr("p0","life0","u8(0)")}unit }} else {{ unit }}; let x = {rd("p0","life0")}; let y = u8(9) / x; {free(0)}unit'))+M
neg['heap-fact-inner-alloc']=S+F(alloc(0,alloc(1,f'{wr("p0","life0","u8(0)")}{free(1)}unit')+f'; let x = {rd("p0","life0")}; let y = u8(9) / x; {free(0)}unit'))+M
pos['heap-fact-inner-alloc-keep']=S+F(alloc(0,alloc(1,f'{wr("p1","life1","u8(0)")}{free(1)}unit')+f'; let x = {rd("p0","life0")}; let y = u8(9) / x; assert(y == u8(9)); {free(0)}unit'))+M
# 6 leaks on every way out
neg['leak-return-outer']=S+F(alloc(0,alloc(1,f'{free(1)}return unit;')+f'; {free(0)}unit'))+M
neg['leak-return-domain']=S+F('let life = lifetime_domain(); if (n == usize(3)) { return unit; } else { unit }; finalize_domain(life); unit')+M
neg['leak-domain-outside']=S+F('let life = lifetime_domain(); unit')+M
neg['leak-domain-one-arm']=S+F('let life = lifetime_domain(); if (n == usize(3)) { finalize_domain(life); unit } else { unit }; unit')+M
neg['leak-break']=S+F(loop(alloc(0,f'if (i == usize(1)) {{ break unit; }} else {{ unit }}; {free(0)}unit')+';'))+M
neg['leak-continue']=S+F(loop(alloc(0,f'if (i == usize(1)) {{ continue(i + usize(1)); }} else {{ unit }}; {free(0)}unit')+';'))+M
pos['free-then-break']=S+F(loop(alloc(0,f'if (i == usize(1)) {{ {free(0)}break unit; }} else {{ unit }}; {free(0)}unit')+';'))+M
pos['free-then-return']=S+F(loop(alloc(0,f'if (i == usize(1)) {{ {free(0)}return unit; }} else {{ unit }}; {free(0)}unit')+';'))+M
neg['double-finalize-loop']=S+F('let life = lifetime_domain(); '+alloc(0,f'{free(0,"life")}unit',dom=False,life='life')+'; finalize_domain(life); unit')+M
# 7 wrong backing
neg['swap-backing']=S+F(alloc(0,alloc(1,f'let e0 = loan_exclusive_read(life0) {{ |z| destroy(p0, z) }}; let f0 = erase_slot<Node>(e0); let e1 = loan_exclusive_read(life1) {{ |z| destroy(p1, z) }}; let f1 = erase_slot<Node>(e1); deallocate(al0, f1); deallocate(al1, f0); finalize_domain(life0); finalize_domain(life1); unit',free(0)+'unit')+'; unit'))+M
neg['swap-pointer']=S+F(alloc(0,alloc(1,free(1).replace('destroy(p1','destroy(p0')+free(0)+'unit',free(0)+'unit')+'; unit'))+M
# 8 double-use of pointer in shared domain after sibling freed
pos['sibling-freed']=S+F('let life = lifetime_domain(); '+alloc(0,alloc(1,f'{free(0,"life",False)}let x = {rd("p1","life")}; assert(x == u8(1)); {free(1,"life",False)}unit',free(0,"life",False)+'unit',dom=False,life='life')+'; unit',dom=False,life='life')+'; finalize_domain(life); unit')+M
neg['sibling-freed-read']=pos['sibling-freed'].replace('ref_from_ptr(read, p1','ref_from_ptr(read, p0')
if __name__=='__main__':
    N=sys.argv[1]; os.makedirs('out',exist_ok=True)
    for kind,d in (('neg',neg),('pos',pos)):
        for n,t in d.items():
            p=f'out/{kind}-{n}'; open(p+'.nl','w').write(t)
            q=subprocess.run([N,p+'.nl'],capture_output=True,text=True)
            if q.returncode: r=q.stderr.strip().split('.nl:')[-1][:120]
            else:
                open(p+'.c','w').write(q.stdout); r='NATIVE'
                for o in (['-O2'],['-O1','-fsanitize=address,undefined']):
                    c=subprocess.run(['gcc-14','-std=c17','-Wall','-Wextra','-Wpedantic','-Werror',*o,p+'.c','-o',p],capture_output=True,text=True)
                    x=subprocess.run([p],capture_output=True,text=True) if not c.returncode else None
                    r+=' cc!' + c.stderr[:100] if x is None else f' rc{x.returncode}{x.stderr[:60]}'
            print(('!! ' if (kind=='neg')==(r[:6]=='NATIVE') else '   ')+f'{kind} {n:32s} {r}')
