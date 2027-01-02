"""heaploop.py NEW [OLD] [--write DIR] [--ids]: a HeapArray that a loop carries, and changes for another one (#2688, cycle 35). Fixed before any version that accepts it was seen.
Right programs: form of what is carried x what a turn does x how the loop is left x how it is written; each is run with 0 to 6 turns, the exit at each turn, and every allocation made to fail in turn; the answer (a digest of the bytes AND of the length) is computed here by a model, and every allocation must have been given back exactly once.
  form  bare (b) | buf (struct Buf { data, used }) | two (b, c) | both (struct Two { a, b })
  act   keep | write | grow (copies, 3 longer) | shrink (to 2) | alt (grow, write, shrink by turns) | push (dynamic array: store, grow when it is full) | inplace (replace in the struct) | swap | one (only the first of two is replaced) | none2 (a request that fails keeps the old one and goes on)
  out   end (after n turns) | mid (breaks at turn m) | num (breaks a number, the owner is released before) | ret (releases and returns from the function at turn m)
  how   turn (the body is a function of one turn) | body (written in the loop) | arms (a continue in each arm)  | flat (no loop: the turns written one after the other; accepted by main 755ffe8b, so that the model and the words are seen to be right)
Wrong programs: W() below, each with the reason for which it must be refused. Facts: right programs that read at a fixed index, because the length holds at the entry and at every continue."""
import sys,os,re,itertools,pathlib,subprocess,tempfile,collections,hashlib
from concurrent.futures import ThreadPoolExecutor
TOP='''struct Buf { data: HeapArray<u8>, used: usize }
struct Two { a: HeapArray<u8>, b: HeapArray<u8> }
fn digest(s: span<read,u8>) -> u32 { loop (i = usize(0), h = u32(7)) { if (i < len(s)) { continue(i + usize(1), { h % u32(65521) } * u32(31) + u32(read(element(s, i)))); } else { break h % u32(65521); } } }
fn copy(to: span<write,u8>, from: span<read,u8>) -> unit { loop (i = usize(0)) { if (i < len(to) && i < len(from)) { store(element(to, i), read(element(from, i))); continue(i + usize(1)); } else { break unit; } } }
fn end(b: HeapArray<u8>) -> u32 { let h = loan_read(b) { |r| digest(array_span(r)) }; release_heap(b); h }
fn mix(a: u32, b: u32) -> u32 { { a % u32(65521) } * u32(17) + { b % u32(65521) } }
'''
# --- the texts of a turn. NAME stands for the owner; the text is an expression that gives the owner of the next turn
def size(b): return f'loan_read({b}) {{ |r| len(array_span(r)) }}'
def put(b,i,v): return f'loan_write({b}) {{ |w| let s = array_span(w); if ({i} < len(s)) {{ store(element(s, {i}), {v}) }} else {{ unit }} }};'
def other(b,n,some='x',none=None,then=''): return f'match try_heap_array<u8>({n}) {{ None => {{ {none or b} }}, Some(x) => {{ loan_read({b}) {{ |r| loan_write(x) {{ |w| copy(array_span(w), array_span(r)) }} }}; release_heap({b}); {then}{some} }}, }}'
GROW='{ room % usize(50) } + usize(3)'
def act(a,b,i):
    if a=='keep': return b
    if a=='write': return put(b,i,'u8(40)')+f' {b}'
    if a=='grow': return f'let room = {size(b)}; '+other(b,GROW)
    if a=='shrink': return other(b,'usize(2)')
    if a=='alt': return f'if ({i} % usize(3) == usize(0)) {{ {act("grow",b,i)} }} else {{ if ({i} % usize(3) == usize(1)) {{ {act("write",b,i)} }} else {{ {act("shrink",b,i)} }} }}'
class Full(Exception): pass
class Heap:
    def __init__(s,fail): s.fail=fail; s.n=0
    def get(s,n):
        s.n+=1; return None if s.n==s.fail else [0]*n
def run(a,v,i,h):
    if a=='keep': return v
    if a=='write':
        if i<len(v): v=v[:]; v[i]=40
        return v
    if a in('grow','shrink'):
        x=h.get(len(v)%50+3 if a=='grow' else 2)
        if x is None: return v
        for j in range(min(len(x),len(v))): x[j]=v[j]
        return x
    if a=='alt': return run(('grow','write','shrink')[i%3],v,i,h)
def digest(v):
    h=7
    for b in v: h=(h%65521)*31+b
    return h%65521
mix=lambda a,b:(a%65521)*17+b%65521
FORMS={'bare':('keep','write','grow','shrink','alt'),'buf':('push','inplace','keep','alt'),'two':('swap','one','swapgrow'),'both':('swap','one','swapgrow')}
def turn(form,a,i):
    """(parameters, types, the text of a turn that ends in an expression of the whole carried thing, its type)"""
    if form=='bare': return [('b','HeapArray<u8>')],act(a,'b',i),'HeapArray<u8>'
    if form=='buf':
        P=[('k','Buf')]; U='let Buf { data: b, used: u } = k; '
        if a=='push': T=U+f'let room = {size("b")}; let big = if (u < room) {{ b }} else {{ {other("b",GROW)} }}; let at = {size("big")}; if (u < at) {{ loan_write(big) {{ |w| let s = array_span(w); if (u < len(s)) {{ store(element(s, u), u8({i} % usize(200)) + u8(1)) }} else {{ unit }} }}; Buf {{ data: big, used: u + usize(1) }} }} else {{ Buf {{ data: big, used: u }} }}'
        elif a=='inplace': T='let room = loan_read(k) { |r| len(array_span(r@data)) }; match try_heap_array<u8>('+GROW+') { None => { k }, Some(x) => { let old = loan_write(k) { |w| replace(w@data, x) }; release_heap(old); k }, }'
        else: T=U+f'let d = {{ {act(a,"b",i)} }}; Buf {{ data: d, used: u }}'
        return P,T,'Buf'
    if form=='both': P=[('k','Two')]; U='let Two { a: b, b: c } = k; '; Z=lambda x,y:f'Two {{ a: {x}, b: {y} }}'
    else: P=[('b','HeapArray<u8>'),('c','HeapArray<u8>')]; U=''; Z=lambda x,y:f'Two {{ a: {x}, b: {y} }}'
    if a=='swap': return P,U+put('b',i,'u8(50)')+' '+Z('c','b'),'Two'
    if a=='one': return P,U+f'let d = {{ {act("grow","b",i)} }}; '+Z('d','c'),'Two'
    return P,U+f'let d = {{ {act("alt","b",i)} }}; '+Z('c','d'),'Two'
def model(form,a,out,n,m,fail):
    h=Heap(fail); two=form in('two','both'); v=h.get(4)
    if v is None: return 0
    if two:
        c=h.get(3)
        if c is None: return 1
    u=0; fin=lambda:mix(digest(v),digest(c)) if two else mix(digest(v),u) if form=='buf' else digest(v)
    for i in range(n):
        if out in('mid','num') and i==m: return fin()+(5 if out=='num' else 0)
        if out=='ret' and i==m: return fin()+9
        if two:
            if a=='swap': v,c=c,run_put(v,i,50)
            elif a=='one': v=run('grow',v,i,h)
            else: v,c=c,run('alt',v,i,h)
        elif form=='buf' and a=='push':
            if u>=len(v): v=run('grow',v,i,h)
            if u<len(v): v=v[:]; v[u]=i%200+1; u+=1
        elif form=='buf' and a=='inplace':
            x=h.get(len(v)%50+3); v=v if x is None else x
        else: v=run(a,v,i,h)
    return fin()+(5 if out=='num' else 0)
def run_put(v,i,z):
    if i<len(v): v=v[:]; v[i]=z
    return v
def make(form,a,out,how):
    P,T,R=turn(form,a,'i'); t=TOP; two=form in('two','both'); I=f'{{ i % usize(1000) }}'
    names=', '.join(p for p,_ in P); sig=', '.join(f'{p}: {y}' for p,y in P)
    def fin(ps):
        if form=='bare': return f'end({ps[0]})'
        if form=='buf': return f'{{ let Buf {{ data: y, used: z }} = {ps[0]}; mix(end(y), u32(z % usize(65521))) }}'
        if form=='both': return f'{{ let Two {{ a: y, b: z }} = {ps[0]}; mix(end(y), end(z)) }}'
        return f'mix(end({ps[0]}), end({ps[1]}))'
    t+=f'fn turn({sig}, i: usize) -> {R} {{ {T} }}\n'
    t+='export(c) fn go(n: usize, m: usize) -> u32 {\n    let f1 = match try_heap_array<u8>(usize(4)) { None => { return u32(0); }, Some(x) => { x }, };\n'
    if two: t+='    let f2 = match try_heap_array<u8>(usize(3)) { None => { release_heap(f1); return u32(1); }, Some(x) => { x }, };\n'
    first={'bare':'f1','buf':'Buf { data: f1, used: usize(0) }','both':'Two { a: f1, b: f2 }'}.get(form)
    if how=='flat':   # seven turns at most, each asked for by itself
        cur=['k0'] if form!='two' else ['k0','l0']
        t+=f'    let k0 = {first or "f1"};\n'+('    let l0 = f2;\n' if form=='two' else '')
        for i in range(7):
            stop=f'usize({i}) >= n'; leave=fin(cur)
            if out=='ret': t+=f'    if (usize({i}) < n && m == usize({i})) {{ return {leave} + u32(9); }} else {{ unit }};\n'
            else: stop=f'{stop} || m == usize({i})' if out in('mid','num') else stop
            t+=f'    if ({stop}) {{ return {leave}{" + u32(5)" if out=="num" else ""}; }} else {{ unit }};\n    let t{i} = turn({", ".join(cur)}, usize({i}));\n'
            if form=='two': t+=f'    let Two {{ a: k{i+1}, b: l{i+1} }} = t{i};\n'; cur=[f'k{i+1}',f'l{i+1}']
            else: cur=[f't{i}']
        return t+f'    {fin(cur)}{" + u32(5)" if out=="num" else ""}\n}}\n'
    carry=[p for p,_ in P]; ent=', '.join(f'{p} = {x}' for p,x in zip(carry,['f1','f2'] if form=='two' else [first]))
    give=fin(carry)+' + u32(5)' if out=='num' else f'Two {{ a: b, b: c }}' if form=='two' else carry[0]
    t+=f'    let z = loop (i = usize(0), {ent}) {{\n        if (i >= n{" || i == m" if out in("mid","num") else ""}) {{ break {give}; }} else {{ unit }};\n'
    if out=='ret': t+=f'        if (i == m) {{ return {fin(carry)} + u32(9); }} else {{ unit }};\n'
    nx='i + usize(1)'
    if how=='turn': body=f'let g = turn({names}, i); '
    else: body=f'let g = {{ {T} }}; '
    if how=='arms':
        if form!='bare' or a not in('grow','shrink'): return None
        body=(f'let room = {size("b")}; ' if a=='grow' else '')+other('b',GROW if a=='grow' else 'usize(2)',some=f'continue({nx}, x);',none=f'continue({nx}, b);')+' '
        t+='        '+body+'\n    };\n'
    elif form=='two': t+='        '+body+f'let Two {{ a: g1, b: g2 }} = g; continue({nx}, g1, g2);\n    }};\n'
    else: t+='        '+body+f'continue({nx}, g);\n    }};\n'
    last='z' if out=='num' else fin(['z']) if form!='two' else '{ let Two { a: y, b: w } = z; mix(end(y), end(w)) }'
    return t+f'    {last}\n}}\n'
# --- wrong ones: name, reason, text of go's loop. F: entry owner of length 8 named f1; n turns
def W():
    H=TOP+'export(c) fn go(n: usize, m: usize) -> u32 {\n    let f1 = match try_heap_array<u8>(usize(8)) { None => { return u32(0); }, Some(x) => { x }, };\n    let f2 = match try_heap_array<u8>(usize(8)) { None => { release_heap(f1); return u32(1); }, Some(x) => { x }, };\n'
    rd=lambda b,i:f'let v = loan_read({b}) {{ |r| read(element(array_span(r), {i})) }};'
    short='match try_heap_array<u8>(usize(2)) { None => { ALT }, Some(x) => { release_heap(b); x }, }'
    new8=short.replace('usize(2)','usize(8)')
    L=lambda body,ent='b = f1',tail='end(z)',pre='release_heap(f2);',brk='break b;':H+f'    {pre}\n    let z = loop (i = usize(0), {ent}) {{\n        if (i >= n) {{ {brk} }} else {{ unit }};\n        {body}\n    }};\n    {tail}\n}}\n'
    C='continue(i + usize(1), g);'; sh='let g = '+short.replace('ALT','b')+'; '+C
    Z=[('old-length-head','length',L(rd('b','usize(7)')+' '+sh)),
     ('old-length-after','length',L(sh,tail=rd('z','usize(7)')+' end(z)')),
     ('old-length-one-arm','length',L(rd('b','usize(7)')+' if (i == m) { '+sh+' } else { '+C.replace('g','b')+' }')),
     ('old-length-only-late','length',L('if (i > usize(3)) { '+rd('b','usize(7)')+' } else { unit }; if (i == usize(3)) { '+sh+' } else { '+C.replace('g','b')+' }')),
     ('old-number','length',L(f'let room = {size("b")}; let g = '+short.replace('ALT','b')+'; if (i < room) { '+rd('g','i').replace('let v =','let v2 =')+' } else { unit }; '+C)),
     ('number-carried','length',L('if (i < room) { '+rd('b','i')+' } else { unit }; let g = '+short.replace('ALT','b')+'; continue(i + usize(1), g, room);',ent='b = f1, room = usize(8)')),
     ('exchanged-length','length',L('let g = '+short.replace('ALT','b')+'; '+rd('c','usize(7)')+' continue(i + usize(1), c, g);',ent='b = f1, c = f2',pre='',brk='release_heap(c); break b;')),
     ('longer-by-one','length',L(rd('b','usize(8)')+' '+C.replace('g','b'))),
     ('old-not-released','release',L('let g = match try_heap_array<u8>(usize(8)) { None => { b }, Some(x) => { x }, }; '+C)),
     ('old-not-released-arms','release',L('match try_heap_array<u8>(usize(8)) { None => { continue(i + usize(1), b); }, Some(x) => { continue(i + usize(1), x); }, }')),
     ('released-and-carried','use',L('release_heap(b); '+C.replace('g','b'))),
     ('released-in-one-arm-and-carried','use',L('if (i == m) { release_heap(b); } else { unit }; '+C.replace('g','b'))),
     ('released-twice','use',L('let g = '+new8.replace('ALT','b').replace('release_heap(b);','release_heap(b); release_heap(b);')+'; '+C)),
     ('carried-twice','use',L('continue(i + usize(1), b, b);',ent='b = f1, c = f2',pre='',brk='release_heap(c); break b;')),
     ('one-of-two-lost','release',L('continue(i + usize(1), c, c);',ent='b = f1, c = f2',pre='',brk='release_heap(c); break b;')),
     ('one-of-two-lost-at-break','release',L('continue(i + usize(1), c, b);',ent='b = f1, c = f2',pre='')),
     ('entry-owner-after','use',L(C.replace('g','b'),tail='release_heap(f1); end(z)')),
     ('entry-owner-read-after','use',L(C.replace('g','b'),tail=rd('f1','usize(0)')+' end(z)')),
     ('entry-owner-inside','use',L(rd('f1','usize(0)')+' '+C.replace('g','b'))),
     ('entered-twice','use',L('continue(i + usize(1), b, c);',ent='b = f1, c = f1',brk='release_heap(c); break b;')),
     ('break-leaks','release',L(C.replace('g','b'),brk='break u32(3);',tail='z')),
     ('return-leaks','release',L('if (i == m) { return u32(4); } else { unit }; '+C.replace('g','b'))),
     ('return-leaks-the-new','release',L('match try_heap_array<u8>(usize(8)) { None => { continue(i + usize(1), b); }, Some(x) => { release_heap(b); if (i == m) { return u32(4); } else { unit }; continue(i + usize(1), x); }, }')),
     ('return-leaks-the-old','release',L('match try_heap_array<u8>(usize(8)) { None => { continue(i + usize(1), b); }, Some(x) => { release_heap(x); return u32(4); }, }')),
     ('none-arm-releases','use',L('match try_heap_array<u8>(usize(8)) { None => { release_heap(b); continue(i + usize(1), b); }, Some(x) => { release_heap(b); continue(i + usize(1), x); }, }')),
     ('result-released-twice','use',L(C.replace('g','b'),tail='release_heap(z); end(z)')),
     ('result-lost','release',L(C.replace('g','b'),tail='u32(0)')),
     ('outer-owner-released','use',L('release_heap(f2); '+C.replace('g','b'),pre='')),
     ('outer-owner-lost','release',L(C.replace('g','b'),pre='')),
     ('moved-in-a-loan','loan',L('let v = loan_read(b) { |r| release_heap(b); u8(0) }; '+C.replace('g','b'))),
     ('continue-in-a-loan','loan',L('let v = loan_read(b) { |r| continue(i + usize(1), b); }; '+C.replace('g','b'))),
     ('ref-left','loan',L('let s = loan_read(b) { |r| array_span(r) }; let g = '+new8.replace('ALT','b')+'; let v = read(element(s, usize(0))); '+C)),
     ('write-through-read','right',L('loan_read(b) { |r| store(element(array_span(r), usize(0)), u8(1)) }; '+C.replace('g','b'))),
     ('other-type','type',L('match try_heap_array<u16>(usize(8)) { None => { continue(i + usize(1), b); }, Some(x) => { release_heap(b); continue(i + usize(1), x); }, }'))]
    # the same in a struct Buf { data, used }: used stands for the length that is known
    B=lambda body,tail='{ let Buf { data: y, used: q } = z; end(y) }',used='usize(8)':L(body,ent=f'k = Buf {{ data: f1, used: {used} }}',tail=tail,brk='break k;'); U='let Buf { data: b, used: u } = k; '; K='continue(i + usize(1), Buf { data: g, used: u });'
    at='loan_read(k) { |r| read(element(array_span(r@data), IDX)) };'
    Z+=[('buf-old-length-head','length',B('let v = '+at.replace('IDX','usize(7)')+' '+U+'let g = '+short.replace('ALT','b')+'; '+K)),
     ('buf-used-not-asked','length',B('if (i < usize(8)) { let v = loan_read(k) { |r| let u = read(r@used); if (u > usize(0)) { read(element(array_span(r@data), u - usize(1))) } else { u8(0) } }; unit } else { unit }; '+U+'let g = '+short.replace('ALT','b')+'; '+K)),
     ('buf-old-number','length',B('let room = loan_read(k) { |r| len(array_span(r@data)) }; '+U+'let g = '+short.replace('ALT','b')+'; if (i < room) { '+rd('g','i')+' } else { unit }; '+K)),
     ('buf-in-place-length','length',B('match try_heap_array<u8>(usize(2)) { None => { unit }, Some(x) => { let old = loan_write(k) { |w| replace(w@data, x) }; release_heap(old); }, }; let v = '+at.replace('IDX','usize(7)')+' continue(i + usize(1), k);')),
     ('buf-in-place-old-span','loan',B('match try_heap_array<u8>(usize(8)) { None => { unit }, Some(x) => { loan_write(k) { |w| let s = array_span(w@data); let old = replace(w@data, x); let v = read(element(s, usize(0))); release_heap(old) }; }, }; continue(i + usize(1), k);')),
     ('buf-in-place-not-released','release',B('match try_heap_array<u8>(usize(8)) { None => { unit }, Some(x) => { let old = loan_write(k) { |w| replace(w@data, x) }; }, }; continue(i + usize(1), k);')),
     ('buf-in-place-new-lost','release',B('match try_heap_array<u8>(usize(8)) { None => { unit }, Some(x) => { unit }, }; continue(i + usize(1), k);')),
     ('buf-opened-and-carried','use',B(U+'release_heap(b); continue(i + usize(1), k);')),
     ('buf-opened-and-lost','release',B(U+'match try_heap_array<u8>(usize(8)) { None => { continue(i + usize(1), Buf { data: b, used: u }); }, Some(x) => { continue(i + usize(1), Buf { data: x, used: u }); }, }')),
     ('buf-break-number','release',L('continue(i + usize(1), k);',ent='k = Buf { data: f1, used: usize(0) }',brk='break u32(loan_read(k) { |r| read(r@used) } % usize(9));',tail='z'))]
    return Z
def FACTS():   # right, and the reading at the head needs a length that holds at the entry and at every continue (34.9): at least 8
    by={n:t for n,_,t in W()}
    return [('fact-same-length',by['old-length-head'].replace('<u8>(usize(2))','<u8>(usize(8))')),('fact-longer','' .join(by['old-length-head'].replace('<u8>(usize(2))','<u8>(usize(16))'))),
     ('fact-not-replaced',by['old-length-one-arm'].replace('<u8>(usize(2))','<u8>(usize(8))')),('fact-after-the-loop',by['old-length-after'].replace('<u8>(usize(2))','<u8>(usize(9))')),
     ('fact-shorter-is-enough',by['old-length-head'].replace('usize(7)','usize(1)')),('fact-exchanged',by['exchanged-length'].replace('<u8>(usize(2))','<u8>(usize(8))')),
     ('fact-buf',by['buf-old-length-head'].replace('<u8>(usize(2))','<u8>(usize(8))')),('fact-buf-in-place',by['buf-in-place-length'].replace('<u8>(usize(2))','<u8>(usize(8))')),('fact-number-asked-again',by['old-number'].replace('if (i < room)','if (i < '+size('g')+')'))]
def MORE():   # right: other types, products in products, loops in loops, an owner that a function received, a length asked again each turn
    G='export(c) fn go(n: usize, m: usize) -> u32 {\n    let f1 = match try_heap_array<TY>(usize(8)) { None => { return u32(0); }, Some(x) => { x }, };\n'
    end4='fn end4(b: HeapArray<u32>) -> u32 { let h = loan_read(b) { |r| let s = array_span(r); if (usize(0) < len(s)) { read(element(s, usize(0))) } else { u32(0) } }; release_heap(b); h }\n'
    out=[('more-u32',TOP+end4+G.replace('TY','u32')+"""    let z = loop (i = usize(0), b = f1) {
        if (i >= n) { break b; } else { unit };
        loan_write(b) { |w| let s = array_span(w); let v = read(element(s, usize(0))); store(element(s, usize(0)), v % u32(1000) + u32(1)) };
        let g = match try_heap_array<u32>(usize(8)) { None => { b }, Some(x) => { loan_read(b) { |r| loan_write(x) { |w| store(element(array_span(w), usize(0)), read(element(array_span(r), usize(0)))) } }; release_heap(b); x }, }; continue(i + usize(1), g);
    };
    end4(z)
}
"""),('more-product-in-product',TOP+'struct Deep { in: Two, n: usize }\n'.replace('in:','pair:')+G.replace('TY','u8')+"""    let f2 = match try_heap_array<u8>(usize(8)) { None => { release_heap(f1); return u32(1); }, Some(x) => { x }, };
    let z = loop (i = usize(0), k = Deep { pair: Two { a: f1, b: f2 }, n: usize(0) }) {
        if (i >= n) { break k; } else { unit };
        loan_write(k) { |w| let p = w@pair; let s = array_span(p@a); if (i < len(s)) { store(element(s, i), u8(9)) } else { unit } };
        let Deep { pair: t, n: c } = k; let Two { a: d, b: e } = t; continue(i + usize(1), Deep { pair: Two { a: e, b: d }, n: i });
    };
    let Deep { pair: t2, n: c2 } = z; let Two { a: d2, b: e2 } = t2; mix(end(d2), end(e2))
}
"""),('more-loop-in-loop',TOP+G.replace('TY','u8')+"""    let z = loop (i = usize(0), b = f1) {
        if (i >= n) { break b; } else { unit };
        let g = loop (j = usize(0), d = b) {
            if (j >= m) { break d; } else { unit };
            let e = match try_heap_array<u8>(usize(5)) { None => { d }, Some(x) => { release_heap(d); x }, }; continue(j + usize(1), e);
        };
        continue(i + usize(1), g);
    };
    end(z)
}
"""),('more-received-and-returned',TOP+"""fn work(b: HeapArray<u8>, n: usize) -> HeapArray<u8> {
    loop (i = usize(0), k = b) {
        if (i < n) { let g = match try_heap_array<u8>(usize(6)) { None => { k }, Some(x) => { release_heap(k); x }, }; continue(i + usize(1), g); } else { break k; }
    }
}
"""+G.replace('TY','u8')+"    let z = work(f1, n); end(work(z, m))\n}\n"),
     ('more-length-asked-at-the-head',TOP+G.replace('TY','u8')+"""    let z = loop (i = usize(0), b = f1) {
        if (i >= n) { break b; } else { unit };
        loan_write(b) { |w| let s = array_span(w); if (usize(7) < len(s)) { store(element(s, usize(7)), u8(3)) } else { unit } };
        let g = match try_heap_array<u8>({ i % usize(4) } * usize(3) + usize(1)) { None => { b }, Some(x) => { release_heap(b); x }, }; continue(i + usize(1), g);
    };
    end(z)
}
""")]
    return out
def every():
    for form,A in FORMS.items():
        for a,out,how in itertools.product(A,('end','mid','num','ret'),('flat','turn','body','arms')):
            s=make(form,a,out,how)
            if s: yield ('right',form,a,out,how),s
    for n,why,s in W(): yield ('wrong',why,n),s
    for n,s in FACTS()+MORE(): yield ('fact',n),s
DRV='''#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include "l.h"
static long k,at,live,twice;static void*T[4096];
void*__real_malloc(size_t);void*__real_calloc(size_t,size_t);void __real_free(void*);static int on;
static void*seen(void*p){if(on&&p){live++;for(int i=0;i<4096;i++)if(!T[i]){T[i]=p;break;}}return p;}
void*__wrap_malloc(size_t n){if(on&&++k==at)return 0;return seen(__real_malloc(n));}
void*__wrap_calloc(size_t n,size_t m){if(on&&++k==at)return 0;return seen(__real_calloc(n,m));}
void __wrap_free(void*p){if(on&&p){int f=0;for(int i=0;i<4096;i++)if(T[i]==p){T[i]=0;f=1;live--;break;}if(!f){twice++;return;}}__real_free(p);}
int main(void){for(int n=0;n<7;n++)for(int m=0;m<(n?n:1);m++)for(at=0;at<11;at++){k=0;live=0;on=1;unsigned long r=go((size_t)n,(size_t)m);on=0;printf("%d %d %ld %lu %ld %ld\\n",n,m,at,r,live,twice);}}
'''
def one(z):
    x,s=z; out=[]
    with tempfile.TemporaryDirectory() as D:
        f=D+'/a.nl'; open(f,'w').write(s)
        for N in V:
            p=subprocess.run([N,'--check','a.nl'],cwd=D,capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]: ?(.*)',p.stderr); code=m[1] if m else str(p.returncode); ran=''; line=re.search(r'a\.nl:(\d+:\d+)',p.stderr)
            if p.returncode==0:
                q=subprocess.run([N,'--emit-c-library','l','a.nl'],cwd=D,capture_output=True,text=True)
                if q.returncode: ran='NO C'
                elif x[0] in('right','fact'):
                    open(D+'/m.c','w').write(DRV); c=subprocess.run('gcc -std=gnu17 -O1 -w -fsanitize=address,undefined -fno-sanitize-recover=all -Wl,--wrap=malloc,--wrap=calloc,--wrap=free -I. m.c l*.c -o m && ./m',shell=True,cwd=D,capture_output=True,text=True)
                    if c.returncode: ran='RAN BADLY '+c.stderr[-200:]
                    else:
                        bad=[l for l in c.stdout.split('\n') if l and ((t:=l.split())[4:]!=['0','0'] or x[0]=='right' and int(t[3])!=model(x[1],x[2],x[3],int(t[0]),int(t[1]),int(t[2])))]; ran='ran' if not bad else f'WRONG VALUE {bad[:2]}' if x[0]=='fact' else f'WRONG VALUE {len(bad)} {bad[0]} model {model(x[1],x[2],x[3],*map(int,bad[0].split()[:3]))}'
            out.append(('ok' if p.returncode==0 else code,ran,(line[1] if line else '')+' '+(m[2][:90] if m else '')))
    return x,out
if __name__=='__main__':
    A=sys.argv[1:]; L=list(every()); print('programs',len(L),collections.Counter(x[0] for x,_ in L),'sha256',hashlib.sha256('\0'.join(s for _,s in L).encode()).hexdigest())
    if '--ids' in A or not A: sys.exit()
    if '--write' in A: d=pathlib.Path(A[A.index('--write')+1]); d.mkdir(parents=True,exist_ok=True); [(d/('.'.join(x)+'.nl')).write_text(s) for x,s in L]; sys.exit()
    V=[os.path.abspath(a) for a in A if a[:2]!='--']; R=[*ThreadPoolExecutor(4).map(one,L)]; C=collections.Counter
    for k,N in enumerate(V):
        print('\n'+os.path.basename(N)); print('| form | '+' | '.join(('flat','turn','body','arms'))+' |   (right ones accepted and run as the model says, of all)')
        for form in FORMS: print('|',form,'|',' | '.join(f"{sum(o[k][1]=='ran' for x,o in R if x[0]=='right' and x[1]==form and x[4]==h)} / {sum(x[0]=='right' and x[1]==form and x[4]==h for x,o in R)}" for h in('flat','turn','body','arms')),'|')
        print('right, refused with',C((x[4],o[k][0]) for x,o in R if x[0]=='right' and o[k][0]!='ok').most_common(14)); bad=[(x,o[k][1]) for x,o in R if o[k][1] and o[k][1]!='ran' and x[0]=='right']; print('right, accepted, not as the model says:',len(bad),bad[:4])
        print('facts of a length, and more:',[(x[1],o[k][0],o[k][1]) for x,o in R if x[0]=='fact'])
        w=[(x,o[k]) for x,o in R if x[0]=='wrong']; print('WRONG ACCEPTED',[x[2] for x,o in w if o[0]=='ok'],'of',len(w)); print('wrong, refused with',C(o[0] for x,o in w).most_common())
        if '--all' in A: [print('  ',*x,'|',*o) for x,o in w]; [print('  ',*x,'|',*o[k]) for x,o in R if x[0]=='right' and o[k][0]!='ok'][:60]
