"""#2422 part 2: a use of a ref written directly, or moved to one or two ordinary helpers."""
OUT='/tmp/w/helpers-plain/'
T={'u8':('u8(1)','u8(5)'),'u16':('u16(300)','u16(5)'),'usize':('usize(1)','usize(5)'),'bool':('false','true'),
   'P':('P { v: u8(1), n: u8(2) }','P { v: u8(5), n: u8(6) }'),'L':('L::F(u8(1))','L::E')}
DECL="struct P { v: u8, n: u8 }\nsum L { E, F(u8) }\n"
def wrap(t): return "" if t=="L" else f"struct W {{ a: {t}, b: u8 }}\nsum S {{ N, Y({t}) }}\n"
HEAP=("match try_allocate_one<%s>() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; let e = into_slot<%s>(raw); let life = lifetime_domain(); "
      "let p = loan_read(life) { |s| initialize(e, %s, s) }; let got = loan_read(life) { |s| %s }; let after = loan_read(life) { |s| read(ref_from_ptr(read, p, s)) }; "
      "let k = loan_exclusive_read(life) { |z| destroy(p, z) }; let f = erase_slot<%s>(k); finalize_domain(life); deallocate(allocation, f); END(after) }, }")
def roots(t,acc,use):
    i=T[t][0]
    yield 'var',f"let x = {i}; let got = loan_{acc}(x) {{ |r| {use('r')} }}; END(x)"
    if t!='L':
        yield 'field',f"let x = W {{ a: {i}, b: u8(3) }}; let got = loan_{acc}(x@a) {{ |r| {use('r')} }}; assert(x@b == u8(3)); let after = x@a; END(after)"
        yield 'sub',f"let x = W {{ a: {i}, b: u8(3) }}; let got = loan_{acc}(x) {{ |held| {use("held@a")} }}; assert(x@b == u8(3)); let after = x@a; END(after)"
        yield 'payload',f"let x = S::Y({i}); let got = loan_{acc}(x) {{ |held| match held {{ N => {{ {i} }}, Y(r) => {{ {use('r')} }}, }} }}; let after = match x {{ N => {{ {i} }}, Y(z) => {{ z }}, }}; END(after)"
    yield 'heap',HEAP%(t,t,i,use(f'ref_from_ptr({acc}, p, s)'),t)
    yield 'heapname',HEAP%(t,t,i,f"let r = ref_from_ptr({acc}, p, s); {use('r')}",t)
OPS={ # name: access, body in terms of @, one use of the ref
 'get':('read','read(@)',True),'getw':('write','read(@)',True),'exch':('write','replace(@, V)',True),
 'put':('write','store(@, V); read(@)',False),'one':('write','if (c) { store(@, V) } else { unit }; read(@)',False),
 'none':('write','if (c) { unit } else { store(@, V) }; read(@)',False),
 'arm':('write','match k { A => { store(@, V); unit }, B => { unit }, }; read(@)',False),
 'twice':('write','let o = replace(@, V); store(@, o); read(@)',False)}
def eq(t,e,v):
    if t=='P': return f"assert({e}@v == {v[1]}); assert({e}@n == {v[2]});"
    if t=='L': return f"let e_{e} = match {e} {{ E => {{ u8(0) }}, F(z) => {{ z }}, }}; assert(e_{e} == {v}); "
    if t=='bool': return f"let e_{e} = if ({e}) {{ u8(1) }} else {{ u8(0) }}; assert(e_{e} == {v}); "
    return f"assert({e} == {v});"
VAL={'P':[(0,'u8(1)','u8(2)'),(0,'u8(5)','u8(6)')],'L':['u8(1)','u8(0)'],'bool':['u8(0)','u8(1)']}
R={'get':(0,0),'getw':(0,0),'exch':(0,1),'put':(1,1),'one':(1,1),'none':(0,0),'arm':(1,1),'twice':(0,0)}
def main():
  for t in T:
    v=VAL.get(t,list(T[t]))
    for op,(acc,body,single) in OPS.items():
        if op in('one','none','arm'): continue
        b=body.replace('V',T[t][1])
        for form in ('direct','helper','two','weak'):
            if form=='weak' and op!='getw': continue
            hacc='read' if form=='weak' else acc
            h=f"fn h(q: ref<{hacc},{t}>) -> {t} {{ {b.replace('@','q')} }}\n"
            if form=='two': h+=f"fn hh(q: ref<{hacc},{t}>) -> {t} {{ h(q) }}\n"
            use=(lambda r: b.replace('@',r)) if form=='direct' else (lambda r: ('hh' if form=='two' else 'h')+f"({r})")
            for name,text in roots(t,acc,use):
                if form=='direct' and not single and name=='heap': continue
                at=text.rindex('END('); close=text.index(')',at)
                end=eq(t,'got',v[R[op][0]])+' '+eq(t,text[at+4:close],v[R[op][1]])+' unit'
                src=DECL+wrap(t)+"sum K { A, B }\n"+(h if form!='direct' else '')+f"fn run(c: bool, k: K) -> unit {{ {text[:at]+end+text[close+1:]} }}\nfn main() -> unit {{ run(true, K::A) }}\n"
                open(f"{OUT}{op}.{t}.{name}-{form}.nl",'w').write(src)
main()
