#!/usr/bin/env python3
"""spread.py DIR -- right programs that hand one or two places to small functions, in every way that Pank has (#2596, cycle 36).
No random numbers. Places x ways of handing x structures of functions; each program in two forms: NAME.split.nl (functions) and
NAME.whole.nl (the same text in place, no functions). The whole form and the model say that a program is right; the split form is the question.
LIST.tsv: name, place, way, shape, row of Track M's table if one is known beforehand, model values for (c, n)."""
import sys,pathlib,itertools
T32='u32'
CASES=[(c,n) for c in(0,1) for n in(0,1,3)]
# place: (type of the cell, way)
PL={'var-ref':('V','ref'),'var-ptr':('V','vptr'),'struct-ref':('S','ref'),'struct-ptr':('S','vptr'),'field-ref':('SF','ref'),
'heap-ref':('H','ref'),'heap-ptr':('H','hptr'),'heapstruct-ref':('HS','ref'),'heapstruct-ptr':('HS','hptr'),'heapfield-ref':('HF','ref'),
'array-span':('A','span'),'element-ref':('AE','ref'),'heaparray-span':('HA','span'),'heapelement-ref':('HAE','ref'),'holder-ref':('HO','holder')}
COMB=lambda a,b:f'if ({a} <= u32(99) && {b} <= u32(99)) {{ {a} * u32(100) + {b} }} else {{ u32(7) }}'
class P:
    def __init__(s,name,split,writes,same):
        s.place,s.way=PL[name]; s.split=split; s.w='write' if writes else 'read'; s.fns={}; s.same=same; s.types=set()
        s.cell='Cell' if s.place in('S','HS') else 'u32'; s.f='@a' if s.cell=='Cell' else ''
    def val(s,v): return f'Cell {{ a: {v}, b: u32(60) }}' if s.place in('S','SF','HS','HF') else v
    def rd(s,h):
        p,x=h
        if s.way=='ref': return f'read({p}{s.f})'
        if s.way=='vptr': return f'loan_read_ptr({p}) {{ |r| read(r{s.f}) }}'
        if s.way=='hptr': return f'{{ let r = ref_from_ptr(read, {p}, {x}); read(r{s.f}) }}'
        if s.way=='span': return f'if ({x} < len({p})) {{ read(element({p}, {x})) }} else {{ u32(0) }}'
        return f'{{ let t = array_span({p}@data); if ({x} < len(t)) {{ read(element(t, {x})) }} else {{ u32(0) }} }}'
    def wr(s,h,v):
        p,x=h
        if s.way=='ref': return f'store({p}{s.f}, {v})'
        if s.way=='hptr': return f'{{ let w = ref_from_ptr(write, {p}, {x}); store(w{s.f}, {v}) }}'
        if s.way=='span': return f'if ({x} < len({p})) {{ store(element({p}, {x}), {v}) }} else {{ unit }}'
        return f'{{ let t = array_span({p}@data); if ({x} < len(t)) {{ store(element(t, {x}), {v}) }} else {{ unit }} }}'
    def par(s,p):
        x=p+'x'
        return {'ref':f'{p}: ref<{s.w},{s.cell}>','vptr':f'{p}: ptr<{s.cell}>','hptr':f'{p}: ptr<{s.cell}>, {x}: ref<read,LifetimeDomain>',
                'span':f'{p}: span<{s.w},u32>, {x}: usize','holder':f'{p}: ref<{s.w},Holder>, {x}: usize'}[s.way]
    def arg(s,h): return h[0] if s.way in('ref','vptr') else f'{h[0]}, {h[1]}'
    def call(s,name,hs,extra,ret,body):
        """body(handles, *extra names) is the text of the function; extra: [(name, type, argument)]"""
        if not s.split: return '{ '+''.join(f'let {n} = {a}; ' for n,_,a in extra if n!=a)+body(hs,*[n for n,_,_ in extra])+' }'
        H=[(x,x+'x') for x in('p','q')[:len(hs)]]
        t=body(H,*[n for n,_,_ in extra])
        s.fns[name]=f'fn {name}({", ".join([*[s.par(h[0]) for h in H],*[f"{n}: {y}" for n,y,_ in extra]])}) -> {ret} {{ {t} }}'
        return f'{name}({", ".join([*map(s.arg,hs),*[a for _,_,a in extra]])})'
    def get(s,h): return s.call('get',[h],[],'u32',lambda H:s.rd(H[0]))
    def put(s,h,v): return s.call('put',[h],[('v','u32',v)],'unit',lambda H,v:s.wr(H[0],v))
    # ------- the place around the body
    def around(s,init,body):
        """init: texts of the start values; body(handles) -> text of type u32"""
        k=s.place; heap=k in('H','HS','HF'); harr=k in('HA','HAE','HO'); n=len(init); T='Cell' if k in('HS','HF') else 'u32'
        pre='';end=[];close='';H=[]
        for i,v in enumerate(init,1):
            undo=' '.join(reversed(end))
            if k in('V','S','SF'): pre+=f'let x{i} = {s.val(v)}; '
            elif heap:
                pre+=f'match try_allocate_one<{T}>() {{ None => {{ {undo} u32(999) }}, Some(g{i}) => {{ let OneBacking {{ allocation: m{i}, raw: w{i} }} = g{i}; let e{i} = into_slot<{T}>(w{i}); '
                d=1 if s.same else i
                if d==i: pre+=f'let d{i} = lifetime_domain(); '
                pre+=f'let p{i} = loan_read(d{d}) {{ |s| initialize(e{i}, {s.val(v)}, s) }}; '; close=' }, }'+close
                end.append(f'let z{i} = loan_exclusive_read(d{d}) {{ |k| destroy(p{i}, k) }}; '+(f'finalize_domain(d{d}); ' if d==i else '')+f'deallocate(m{i}, erase_slot<{T}>(z{i}));')
            elif k in('A','AE'): pre+=f'let x{i} = Array<u32,4>{{ u32(0), u32(1), {v}, u32(3) }}; '
            else:
                pre+=f'match try_heap_array<u32>(usize(4)) {{ None => {{ {undo} u32(999) }}, Some(h{i}) => {{ loan_write(h{i}) {{ |w| store(element(array_span(w), usize(2)), {v}) }}; '; close=' }, }'+close
                if k=='HO': pre+=f'let o{i} = Holder {{ data: h{i}, n: usize(4) }}; '; end.append(f'let Holder {{ data: b{i}, n: c{i} }} = o{i}; release_heap(b{i});')
                else: end.append(f'release_heap(h{i});')
        L='loan_write' if s.w=='write' else 'loan_read'; o='';c=''
        for i in range(1,n+1):
            if s.way=='vptr': o+=f'let p{i} = loan_read(x{i}) {{ |r| ptr_from_ref(r) }}; '; H.append((f'p{i}','')); continue
            if heap:
                d=1 if s.same else i
                if d==i: o+=f'loan_read(d{i}) {{ |s{i}| '; c+=' }'
                if s.way=='hptr': H.append((f'p{i}',f's{d}'))
                else: o+=f'let r{i} = ref_from_ptr({s.w}, p{i}, s{d}); '; H.append((f'r{i}@a' if k=='HF' else f'r{i}',''))
                continue
            x={'HA':'h','HAE':'h','HO':'o'}.get(k,'x')+str(i); o+=f'{L}({x}) {{ |r{i}| '; c+=' }'
            if k in('V','S'): H.append((f'r{i}',''))
            elif k=='SF': H.append((f'r{i}@a',''))
            elif k=='HO': H.append((f'r{i}','usize(2)'))
            else:
                o+=f'let t{i} = array_span(r{i}); '
                if k in('A','HA'): H.append((f't{i}','usize(2)'))
                else: o+=f'let y{i} = element(t{i}, usize(2)); '; H.append((f'y{i}',''))
        b=o+body(H)+c
        return pre+(f'let out = {{ {b} }}; '+' '.join(reversed(end))+' out' if end else b)+close
TABLE='let tb = Array<u32,10>{'+', '.join(f'u32({10+i})' for i in range(10))+'}; '
AT=lambda w:f'loan_read(tb) {{ |b| read(element(array_span(b), usize({w}))) }}'
A1,A2='if (c) { u32(5) } else { u32(2) }','if (c) { u32(8) } else { u32(40) }'
a1=lambda c:5 if c else 2
a2=lambda c:8 if c else 40
# shape: (places, writes, body(P, handles), model(c, n), row)
def S():
    def chain(p,H):
        if not p.split: return p.get(H[0])
        inner=lambda K:p.get(K[0]); mid=lambda K:p.call('middle',K,[],'u32',inner); return p.call('outer',H,[],'u32',mid)
    def putget(p,H): return f'let a = {p.get(H[0])}; {p.put(H[0],"u32(11)")}; let b = {p.get(H[0])}; '+COMB('a','b')
    bump=lambda p:lambda K:f'let v = {p.rd(K[0])}; '+p.wr(K[0],'if (v < u32(50)) { v + u32(1) } else { u32(0) }')
    def loop(p,H): return f'loop (i = usize(0)) {{ if (i < n) {{ {p.call("bump",H,[],"unit",bump(p))}; continue(i + usize(1)); }} else {{ break unit; }} }}; '+p.get(H[0])
    def arm(p,H): return f'let o = if (c) {{ Option<u32>::Some(u32(1)) }} else {{ Option<u32>::None }}; match o {{ None => {{ u32(28) }}, Some(k) => {{ {p.get(H[0])} }}, }}'
    def pick(p,H): return p.call('pick',H,[('c','bool','c')],'u32',lambda K,c:f'if ({c}) {{ {p.rd(K[0])} }} else {{ {p.rd(K[1])} }}')
    def choose(p,H): return p.call('choose',H,[('c','bool','c')],'u32',lambda K,c:f'let k = if ({c}) {{ {K[0][0]} }} else {{ {K[1][0]} }}; '+p.rd(('k',K[0][1])))
    def copy(p,H): return p.call('copy',H,[],'unit',lambda K:f'let v = {p.rd(K[1])}; '+p.wr(K[0],'v'))+f'; let a = {p.get(H[0])}; let b = {p.get(H[1])}; '+COMB('a','b')
    def exch(p,H): return p.call('trade',H,[],'unit',lambda K:f'let v = {p.rd(K[0])}; let u = {p.rd(K[1])}; {p.wr(K[0],"u")}; {p.wr(K[1],"v")}')+f'; let a = {p.get(H[0])}; let b = {p.get(H[1])}; '+COMB('a','b')
    def maybe(p,H): return 'match '+p.call('maybe',H,[('c','bool','c')],'Option<u32>',lambda K,c:f'if ({c}) {{ let v = {p.rd(K[0])}; Option<u32>::Some(v) }} else {{ Option<u32>::None }}')+' { None => { u32(6) }, Some(v) => { v }, }'
    def pair(p,H): return 'let t = '+p.call('look',H,[('c','bool','c')],'Two',lambda K,c:f'let v = {p.rd(K[0])}; Two {{ v: v, ok: {c} }}')+'; if (t@ok) { t@v } else { u32(0) }'
    def cap(p,H): return TABLE+'let w = '+p.call('cap',H,[],'u32',lambda K:f'let v = {p.rd(K[0])}; if (v < u32(9)) {{ v }} else {{ u32(9) }}')+'; '+AT('w')
    def trust(p,H): return TABLE+f'{p.put(H[0],"u32(3)")}; let w = {p.get(H[0])}; '+AT('w')
    def early(p,H):
        if p.split: return p.call('early',H,[],'u32',lambda K:f'let v = {p.rd(K[0])}; if (v == u32(2)) {{ return u32(77); }} else {{ }}; v')
        return f'let v = {p.rd(H[0])}; if (v == u32(2)) {{ u32(77) }} else {{ v }}'
    def cb(a,b): return a*100+b
    return {'get':(1,0,lambda p,H:p.get(H[0]),lambda c,n:a1(c),''),'chain':(1,0,chain,lambda c,n:a1(c),''),
    'putget':(1,1,putget,lambda c,n:cb(a1(c),11),''),'loop':(1,1,loop,lambda c,n:a1(c)+n,''),'arm':(1,0,arm,lambda c,n:a1(c) if c else 28,''),
    'pick':(2,0,pick,lambda c,n:a1(c) if c else a2(c),''),'choose':(2,0,choose,lambda c,n:a1(c) if c else a2(c),'17'),
    'copy':(2,1,copy,lambda c,n:cb(a2(c),a2(c)),''),'trade':(2,1,exch,lambda c,n:cb(a2(c),a1(c)),''),
    'maybe':(1,0,maybe,lambda c,n:a1(c) if c else 6,''),'pair':(1,0,pair,lambda c,n:a1(c) if c else 0,''),
    'cap':(1,0,cap,lambda c,n:10+a1(c),'7-1'),'trust':(1,1,trust,lambda c,n:13,'8-1'),'early':(1,0,early,lambda c,n:77 if a1(c)==2 else a1(c),'')}
SH=S()
def program(pl,sh,split):
    n,w,body,model,_=SH[sh]; p=P(pl,split,w,sh=='choose')
    go='export(c) fn r_go(c: bool, n: usize) -> u32 { '+p.around([A1,A2][:n],lambda H:body(p,H))+' }'
    fns=list(p.fns.values()); t=go+'\n'.join(['',*fns]); head=''
    if 'Cell' in t: head+='struct Cell { a: u32, b: u32 }\n'
    if 'Holder' in t: head+='struct Holder { data: HeapArray<u32>, n: usize }\n'
    if 'Two' in t: head+='struct Two { v: u32, ok: bool }\n'
    return head+'\n'.join([*fns,go])+'\n'
def all_():
    for pl in PL:
        for sh,(n,w,_,model,row) in SH.items():
            if PL[pl][1]=='vptr' and w: continue      # a ptr to a variable can only be read
            r='33' if PL[pl][1]=='vptr' else ''; r='33 34' if r and sh=='choose' else r or row
            yield f'{pl}.{sh}',pl,sh,r,[model(c,n) for c,n in CASES]
if __name__=='__main__':
    D=pathlib.Path(sys.argv[1]); D.mkdir(parents=True,exist_ok=True); L=[]
    for k,pl,sh,r,m in all_():
        for f in(True,False): (D/f'{k}.{"split" if f else "whole"}.nl').write_text(program(pl,sh,f))
        L.append('\t'.join([k,pl.rsplit('-',1)[0],pl.rsplit('-',1)[1],sh,r or '-',' '.join(map(str,m))]))
    (D/'LIST.tsv').write_text('\n'.join(L)+'\n'); print(len(L),'programs')
