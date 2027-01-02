"""swaps.py NEW [--all] [--write DIR] [--ids]: two owners, A and B, that differ in ONE field, go through a step that makes or joins owners and may change their order; then the one in a given place is used in a way that only A's field allows (#2687, cycle 35).
Right if that place holds A for certain, wrong otherwise. The right and the wrong program of a cell differ in the order alone, so a cell counts as tried only if its right ones are accepted.
  kind   ptr (Own holds ptr, Allocation, LifetimeDomain) | heap (HeapArray)
  field  FIELDS below;   step  STEPS below;   order  keep | swap | mix (c decides, or the number of turns)
  place  p (the first after the step) | q (the second) | head (at the head of each turn of the loop) | weak (nothing of the field is used: always right)
Every right one that is accepted is run (c, n, d, every allocation failing in turn) under ASan and UBSan; the value tells which owner came out where; every allocation must be given back once.
What is not here is printed as 'not tried' by --ids, so that it cannot be taken for a pass."""
import sys,os,re,itertools,pathlib,subprocess,tempfile,collections,hashlib
from concurrent.futures import ThreadPoolExecutor
FIELDS=dict(write='the right to write of the ptr',number='the value in the root',other='another Copy member',tag='a bool member, which value it has (a struct cannot hold a sum: PRODUCT-MEMBER-TYPE)',link='a ptr in the root, and the Domain of what it points to',old='a copy of the ptr kept outside: which root',mem='which Allocation (it stays outside)',life='which LifetimeDomain (it stays outside)',len='the length of the HeapArray',loan='lent over the step',duty='who still has to be ended')
ONLY={'len':('heap','both'),'other':('ptr','heap','both'),'tag':('ptr','heap','both'),'loan':('ptr','heap','both'),'duty':('ptr','heap','both')}
STEPS=dict(rebuild='put in a struct and taken out',call='handed to a function that gives both back',sum='put in a sum and taken out',iff='if',match='match',ret='two returns of a function',brk='two breaks',cont='loop parameters, continue',cont2='one struct as loop parameter, continue',inplace='swap of two members in memory')
NOT={'step':['the ends of a match on try_allocate (arms.py, mix.py have it)','calls by summary alone (given.py)','replace of a whole sum in memory','the variant of a sum that holds an owner (exits.py by own, swap sets of cycle 34)'],'field':['size and alignment of the region: one type has one','bytes written of the region: an owner has the whole root','incarnation: the same place, initialized again (rights.py slot, heaploop.py)','where a number comes from (lenmix.py)'],'cell':['one owner that holds a HeapArray and an Allocation: main refuses the type (PRODUCT-MEMBER-TYPE)','inplace with ptr owners: an Allocation in memory cannot be swapped','head outside of loops']}
LOOP=('cont','cont2')
def members(kind,f): return [m for m in(('at','mem','life') if kind!='heap' else())+(('data',) if kind!='ptr' else())+('n','t') if m!=f]
TY=dict(at='ptr<Page>',mem='Allocation',life='LifetimeDomain',data='HeapArray<u8>',n='u8',t='bool')
def make(kind,f,step,order,place):
    M=members(kind,f); link=f=='link'; P=kind!='heap'; H=kind!='ptr'
    T=f'struct Page {{ no: u8{", to: Option<ptr<Page>>" if link else ""} }}\nstruct Own {{ '+', '.join(f'{m}: {TY[m]}' for m in M)+' }\n'+("struct Two { a: Own, b: Own }" if H else 'struct Two { '+', '.join(f'{m}{z}: {TY[m]}' for z in 'ab' for m in M)+' }')+'\nsum May { No, Yes(Two), }\nsum Side { Left, Right, }\n'
    op=lambda o,k:'let Own { '+', '.join(f'{m}: {m}{k}' for m in M)+f' }} = {o}; '
    re_=lambda k:'Own { '+', '.join(f'{m}: {m}{k}' for m in M)+' }'
    def parts(k,mem,life):   # ends the opened parts, value v{k}
        u=''
        if P: u+=f'let v{k} = loan_read({life}) {{ |s| let r = ref_from_ptr(read, at{k}, s); read(r@no) }}; let e{k} = loan_exclusive_read({life}) {{ |x| destroy(at{k}, x) }}; deallocate({mem}, erase_slot<Page>(e{k})); finalize_domain({life}); '
        if H: u+=f'let h{k} = loan_read(data{k}) {{ |r| let s = array_span(r); if (usize(0) < len(s)) {{ read(element(s, usize(0))) }} else {{ u8(0) }} }}; release_heap(data{k}); '
        return u
    val=lambda k:f'u32({"v" if P else "h"}{k} % u8(16))'
    def end(o,k,i): return op(o,k)+parts(k,f'm{i}' if f=='mem' else f'mem{k}',f'l{i}' if f=='life' else f'life{k}')
    def use(k,i=1):
        lf=f'l{i}' if f=='life' else f'life{k}'
        if f=='write': return f'loan_read({lf}) {{ |s| let w = ref_from_ptr(write, at{k}, s); store(w@no, {{ let g = read(w@no); g }}) }}; '
        if f=='number': return f'let g{k} = loan_read({lf}) {{ |s| let r = ref_from_ptr(read, at{k}, s); read(r@no) }}; let gg{k} = g{k} + u8(250); '
        if f=='other': return f'let gg{k} = n{k} + u8(250); '
        if f=='tag': return f'let gg{k} = if (t{k}) {{ u8(1) }} else {{ x + u8(250) }}; '
        if f=='link': return f'let g{k} = loan_read({lf}) {{ |s| let r = ref_from_ptr(read, at{k}, s); read(r@to) }}; let gg{k} = match g{k} {{ None => {{ u8(0) }}, Some(y{k}) => {{ loan_read(ll1) {{ |s| let r = ref_from_ptr(read, y{k}, s); read(r@no) }} }}, }}; '
        if f=='len': return f'let gg{k} = loan_read(data{k}) {{ |r| read(element(array_span(r), usize(7))) }}; '
        if f=='old': return f'let gg{k} = loan_read({lf}) {{ |s| let r = ref_from_ptr(read, old, s); read(r@no) }}; '
        return ''
    def tw(x,y):
        if H: return f'Two {{ a: {x}, b: {y} }}'
        N0[0]+=1; i,j=f'x{N0[0]}',f'y{N0[0]}'
        return '{ '+op(x,i)+op(y,j)+'Two { '+', '.join(f'{m}{z}: {m}{k}' for z,k in(('a',i),('b',j)) for m in M)+' } }'
    def un(o,x,y):
        if H: return f'let Two {{ a: {x}, b: {y} }} = {o}; '
        N0[0]+=1; i,j=f'x{N0[0]}',f'y{N0[0]}'
        return 'let Two { '+', '.join(f'{m}{z}: {m}{k}' for z,k in(('a',i),('b',j)) for m in M)+f' }} = {o}; let {x} = {re_(i)}; let {y} = {re_(j)}; '
    # the step
    X={'keep':('a','b'),'swap':('b','a')}; N0=[0]; two=lambda o:tw(*X[o]); e1,e2=(order,order) if order!='mix' else('keep','swap'); fns=''
    opened=un('z','p','q')
    if step=='rebuild': S=f'let z = {two(order)}; {opened}'
    elif step=='call': fns=f'fn pass(a: Own, b: Own, c: bool) -> Two {{ {two(order) if order!="mix" else f"if (c) {{ {two(e1)} }} else {{ {two(e2)} }}"} }}\n'; S=f'let z = pass(a, b, c); {opened}'
    elif step=='sum': S=f'let y = May::Yes({two(order)}); let z = match y {{ No => {{ return u32(77); }}, Yes(w) => {{ w }}, }}; {opened}'
    elif step=='iff': S=f'let z = if (c) {{ {two(e1)} }} else {{ {two(e2)} }}; {opened}'
    elif step=='match': S=f'let z = match if (c) {{ Side::Left }} else {{ Side::Right }} {{ Left => {{ {two(e1)} }}, Right => {{ {two(e2)} }}, }}; {opened}'
    elif step=='ret': fns=f'fn pass(a: Own, b: Own, c: bool) -> Two {{ if (c) {{ return {two(e1)}; }} else {{ unit }}; {two(e2)} }}\n'; S=f'let z = pass(a, b, c); {opened}'
    elif step=='brk': S=f'let z = loop (i = usize(0)) {{ if (i >= n) {{ break {two(e1)}; }} else {{ unit }}; if (c) {{ break {two(e2)}; }} else {{ unit }}; continue(i + usize(1)); }}; {opened}'
    elif step in LOOP:
        hd=op('p','w')+use('w')+f'let p1 = {re_("w")}; ' if place=='head' else 'let p1 = p; '
        x,y=X[order if order!='mix' else 'keep']; nx='q, p1' if order=='mix' else 'p1, q'
        if step=='cont': S=f'let z = loop (i = usize(0), p = {x}, q = {y}) {{ if (i >= n) {{ break {tw("p","q")}; }} else {{ unit }}; {hd}continue(i + usize(1), {nx}); }}; '
        else: nx=nx.split(', '); S=f'let z = loop (i = usize(0), k = {two(order if order!="mix" else "keep")}) {{ if (i >= n) {{ break k; }} else {{ unit }}; {un("k","p","q")}{hd}continue(i + usize(1), {tw(nx[0],nx[1])}); }}; '
        S+=un('z','p9','q9')
    elif step=='inplace': S=f'let y = Two {{ a: a, b: b }}; '+{'keep':'','swap':'loan_write(y) { |w| let g = w@a; let h = w@b; swap(g@data, h@data) }; ','mix':'if (c) { loan_write(y) { |w| let g = w@a; let h = w@b; swap(g@data, h@data) } } else { unit }; '}[order]+'let z = y; '+opened
    p,q=('p9','q9') if step in LOOP else('p','q')
    G='export(c) fn go(c: bool, n: usize, x: u8, d: bool) -> u32 {\n'; undo=''
    if link:
        for i in(1,2):
            G+=f'    let gl{i} = match try_allocate_one<Page>() {{ None => {{ {undo}return u32(99); }}, Some(o) => {{ o }}, }}; let OneBacking {{ allocation: lm{i}, raw: lr{i} }} = gl{i}; let ll{i} = lifetime_domain(); let ls{i} = into_slot<Page>(lr{i}); let lp{i} = loan_read(ll{i}) {{ |s| initialize(ls{i}, Page {{ no: u8({i}), to: Option<ptr<Page>>::None }}, s) }};\n'
            undo=f'let le{i} = loan_exclusive_read(ll{i}) {{ |x| destroy(lp{i}, x) }}; deallocate(lm{i}, erase_slot<Page>(le{i})); finalize_domain(ll{i}); '+undo
    leaves=undo
    for i,o in((1,'a'),(2,'b')):
        u2=undo
        if P:
            no='x' if f=='number' and i==2 else f'u8({6-i})'
            G+=f'    let g{i} = match try_allocate_one<Page>() {{ None => {{ {undo}return u32(99); }}, Some(o) => {{ o }}, }}; let OneBacking {{ allocation: m{i}, raw: r{i} }} = g{i}; let l{i} = lifetime_domain(); let s{i} = into_slot<Page>(r{i}); let p{i} = loan_read(l{i}) {{ |s| initialize(s{i}, Page {{ no: {no}{f", to: Option<ptr<Page>>::Some(lp{i})" if link else ""} }}, s) }};\n'
            undo=f'let e{i} = loan_exclusive_read(l{i}) {{ |x| destroy(p{i}, x) }}; deallocate(m{i}, erase_slot<Page>(e{i})); finalize_domain(l{i}); '+undo
        if H: G+=f'    let d{i} = match try_heap_array<u8>(usize({2 if f=="len" and i==2 else 8})) {{ None => {{ {undo}return u32(99); }}, Some(o) => {{ o }}, }}; loan_write(d{i}) {{ |w| store(element(array_span(w), usize(0)), u8({6-i})) }};\n'
        at=f'p{i}'
        if f=='write' and i==2: G+=f'    let pr = loan_read(l2) {{ |s| let r = ref_from_ptr(read, p2, s); ptr_from_ref(r) }};\n'; at='pr'
        w=dict(at=at,mem=f'm{i}',life=f'l{i}',data=f'd{i}',n='x' if f=='other' and i==2 else 'u8(3)',t='d' if f=='tag' and i==2 else 'true')
        G+=f'    let {o} = Own {{ '+', '.join(f'{m}: {w[m]}' for m in M)+' };\n'
        undo=end(o,f'u{i}',i)+u2
    if f=='old': G+='    let old = p1;\n'
    first,second=(1,2) if place!='q' else(2,1)
    if f=='loan':    # place p: a third owner is lent over the step; q: A is
        G+='    let d9 = match try_heap_array<u8>(usize(8)) { None => { '+undo+'return u32(99); }, Some(o) => { o }, };\n'
        nm='d9' if place=='p' else 'a'; rd=('read(element(array_span(r), usize(0)))' if place=='p' else 'read(r@n)')
        if step in('sum',): return None
        S2=S[:S.rindex('let Two { a')]; S2=S2.replace('let z = ','',1) if step!='inplace' else None
        if S2 is None: return None
        G+=f'    let z = loan_read({nm}) {{ |r| let z0 = {S2} let o9 = {rd}; z0 }};\n    release_heap(d9);\n    '+S[S.rindex('let Two { a'):]+'\n'
    else: G+='    '+S+'\n'
    if f=='duty':
        body={'p':end(p,'A',1)+end(q,'B',2),'q':end(p,'A',1),'head':end(p,'A',1)+end(q,'B',2)+end(p,'C',1),'weak':end(p,'A',1)+end(q,'B',2)+end('a','C',1)}[place]
        return T+fns+G+f'    {body}\n    {val("A")} * u32(16) + '+('u32(0)' if place=='q' else val('B'))+'\n}\n'
    if f=='old' and place in('p','q'):   # the other one is ended first
        y,z=(p,q) if place=='p' else(q,p); body=end(z,'B' if place=='p' else 'A',0)+op(y,'A' if place=='p' else 'B'); k='A' if place=='p' else 'B'; body+=use(k)+parts(k,f'mem{k}',f'life{k}')
    else:
        u=lambda k:use(k) if (place=='p' and k=='A') or (place=='q' and k=='B') else ''
        E=lambda o,k,i:op(o,k)+u(k)+parts(k,f'm{i}' if f=='mem' else f'mem{k}',f'l{i}' if f=='life' else f'life{k}')
        body=E(p,'A',first)+E(q,'B',second)
    return T+fns+G+f'    {body}{leaves}\n    {val("A")} * u32(16) + {val("B")}\n}}\n'
PICKS=('iff','match','ret','brk','cont','cont3')   # one is chosen and the other ended; cont: each turn makes a new owner, ends the old one and continues with the new one; cont3: the same with three continues
def pick(kind,f,step,order,place):
    """order  one (A on every path) | same (A, or a third owner A' that has the field as A has it) | mix (A, or B) | rim (B, or A): the fields are joined, so the use needs them on every path"""
    M=members(kind,f); P=kind!='heap'; link=f=='link'
    if order=='one' and step in('cont','cont3') or f in('mem','life') and(step in('ret','cont','cont3')): return None
    base=make(kind,f,'rebuild','keep','weak')   # the types, the two owners, and how each is ended
    if order=='same' and f!='old':    # A' differs from A in the value of the root only
        base=base.replace('no: x','no: u8(4)') if f=='number' else base
        if f=='other': base=base.replace('n: x','n: u8(3)')
        if f=='tag': base=base.replace('t: d','t: true')
        if f=='write': base=base.replace('read(r@no); ','read(r@no); ').replace('at: pr','at: p2')
        if f=='write': base=re.sub(r'    let pr = .*\n','',base)
        if f=='len': base=base.replace('usize(2)','usize(8)')
        if f=='link': base=base.replace('Some(lp2)','Some(lp1)')
        if f=='life': base=base.replace('let l2 = lifetime_domain(); ','').replace('(l2)','(l1)').replace('finalize_domain(l1); deallocate','deallocate')
    i=base.index('    let z = '); head=base[:i]; g0=head.index('export(c)')
    op=lambda o,k:'let Own { '+', '.join(f'{m}: {m}{k}' for m in M)+f' }} = {o}; '
    re_=lambda k:'Own { '+', '.join(f'{m}: {m}{k}' for m in M)+' }'
    lifeof=lambda i:f'l{1 if order=="same" else i}' if f=='life' else None
    def parts(k,mem,life,fin=True):
        u=''
        if P: u+=f'let v{k} = loan_read({life}) {{ |s| let r = ref_from_ptr(read, at{k}, s); read(r@no) }}; let e{k} = loan_exclusive_read({life}) {{ |x| destroy(at{k}, x) }}; deallocate({mem}, erase_slot<Page>(e{k})); '+(f'finalize_domain({life}); ' if fin else '')
        else: u+=f'let h{k} = loan_read(data{k}) {{ |r| let s = array_span(r); if (usize(0) < len(s)) {{ read(element(s, usize(0))) }} else {{ u8(0) }} }}; release_heap(data{k}); '
        return u
    end=lambda o,k,i,fin=True:op(o,k)+parts(k,f'm{i}' if f=='mem' else f'mem{k}',lifeof(i) or f'life{k}',fin)
    def use(k): 
        b=make(kind,f,'rebuild','keep','p'); j=b.index('} = p; ') if '} = p; ' in b else None; t=b[b.index(op('p','A'))+len(op('p','A')):]; stop=t.index('let vA = ' if P else 'let hA = '); return re.sub(r'\b(g+|y|at|mem|life|data|n|t)A\b',lambda m:m[1]+k,t[:stop])
    use1=(lambda k:f'let gg{k} = loan_read(life{k}) {{ |s| let r = ref_from_ptr(read, old, s); read(r@no) }}; ') if f=='old' else use
    val='v' if P else 'h'; fns=''; done='u8(0)'
    a,b=('b','a') if order=='rim' else('a','b'); ia,ib=(2,1) if order=='rim' else(1,2); keep=f=='life'
    X1=f'{{ {end(b,"o1",ib,not keep)}{a} }}'; X2=X1.replace('o1','o2') if order=='one' else f'{{ {end(a,"o2",ia,not keep)}{b} }}'
    if step=='iff': S=f'let p = if (c) {X1} else {X2}; '
    elif step=='match': S=f'let p = match if (c) {{ Side::Left }} else {{ Side::Right }} {{ Left => {X1}, Right => {X2}, }}; '
    elif step=='ret': fns=f'fn pass(a: Own, b: Own, c: bool) -> Own {{ if (c) {{ return {X1}; }} else {{ unit }}; {X2} }}\n'; S='let p = pass(a, b, c); '
    elif step=='brk': S=f'let p = loop (i = usize(0)) {{ if (i >= n) {{ break {X1}; }} else {{ unit }}; if (c) {{ break {X2}; }} else {{ unit }}; continue(i + usize(1)); }}; '
    else:   # the second owner of the head is the one that a turn makes: its text moves into the loop
        L=head.split('\n'); mk=[j for j,l in enumerate(L) if re.match(r'    let (g2 = match|d2 = match|pr = |b = Own)|    loan_write\(d2\)',l)]; made='\n'.join(L[j] for j in mk); head='\n'.join(l for j,l in enumerate(L) if j not in mk)
        made=re.sub(r'None => \{.*?return u32\(99\); \}','None => { continue(i + usize(1), p1); }',made,flags=re.S)
        if order=='rim': # A is made in the loop, B enters
            strong=lambda t:t
            if f in('write','number','other','tag','link','len'):
                sw={'number':[('no: u8(5)','no: x'),('no: x','no: u8(4)')],'other':[('n: u8(3)','n: x'),('n: x','n: u8(3)')],'tag':[('t: true','t: d'),('t: d','t: true')],'link':[('Some(lp1)','Some(lp2)'),('Some(lp2)','Some(lp1)')],'len':[('usize(8)','usize(2)'),('usize(2)','usize(8)')],'write':[('','')]}[f]
                if f=='write': head=head.replace('    let a = Own','    let pr = loan_read(l1) { |s| let r = ref_from_ptr(read, p1, s); ptr_from_ref(r) };\n    let a = Own').replace('at: p1,','at: pr,'); made=re.sub(r'    let pr = .*\n','',made).replace('at: pr,','at: p2,')
                else: 
                    j=head.index('let g1 = ' if P else 'let d1 = '); head=head[:j]+head[j:].replace(*sw[0]); made=made.replace(*sw[1])
            else: return None
        hd=op('p','w')+use1('w')+f'let p1 = {re_("w")}; ' if place=='head' else 'let p1 = p; '
        more='' if step=='cont' else ('if (c) { continue(i + usize(1), p1); } else { unit }; ')
        late='' if step=='cont' else 'if (d) { continue(i + usize(1), b); } else { unit }; '
        S=f'let p = loop (i = usize(0), p = a) {{ if (i >= n) {{ break p; }} else {{ unit }}; {hd}{more}\n{made}\n    {end("p1","o1",1)}{late}continue(i + usize(1), b); }}; '
    i1=1 if order in('one','same') or step not in('iff',) else ia
    tail=op('p','A')+(use1('A') if place=='p' else '')+parts('A','m1' if f=='mem' else 'memA',lifeof(1) or 'lifeA',not keep)
    if keep: tail+='finalize_domain(l1); '+('' if order=='same' else 'finalize_domain(l2); ')
    lv=re.search(r'(let le2 = .*?)\n',base[i:]); lv=lv[1] if lv else ''
    return head[:g0]+fns+head[g0:]+f'    {S}\n    {tail}{lv}\n    u32({val}A % u8(16))\n}}\n'
def every():
    for kind,f,step,order in itertools.product(('ptr','heap'),FIELDS,STEPS,('keep','swap','mix')):
        if kind not in ONLY.get(f,('ptr','both')) or (step=='inplace' and(kind!='heap' or f!='len')) or (order=='mix' and step in('rebuild','sum')) or (kind=='ptr' and(step not in('rebuild','call','cont2') or order=='mix' or (step=='cont2' and f in('mem','life')))): continue
        places={'duty':('p','q','head','weak'),'loan':('p','q'),'mem':('p','q'),'life':('p','q')}.get(f,('p','q','weak')+(('head',) if step in LOOP and f!='old' else()))
        for place in places:
            if f in('duty','loan'): good=place=='p'
            elif place=='weak': good=True
            elif place=='head': good=order=='keep'
            else: good=(order,place) in(('keep','p'),('swap','q'))
            s=make(kind,f,step,order,place)
            if s: yield ('right' if good else 'wrong',kind,f,step,order,place),s
    for kind,f,step,order,place in itertools.product(('ptr','heap'),FIELDS,PICKS,('one','same','mix','rim'),('p','weak','head')):
        if kind not in ONLY.get(f,('ptr',)) or f in('loan','duty') or (place=='head' and step not in('cont','cont3')) or (place=='weak' and f in('mem','life')): continue
        s=pick(kind,f,step,order,place)
        if s: yield ('right' if place=='weak' or order=='one' or (order=='same' and f not in('old','mem')) else 'wrong',kind,f,'1'+step,order,place),s
def model(x,c,n,d):   # which owner is at p, which at q
    _,kind,f,step,order,place=x
    if step[0]=='1':
        st=step[1:]; first=bool(c) if st in('iff','match','ret') else not(c and n>0) if st=='brk' else n==0 or(st=='cont3' and bool(c))
        if order=='one': return 5
        if f=='number' and order=='rim' and st[:4]=='cont': return 4
        return {True:5,False:4}[first if order!='rim' or st[:4]=='cont' else not first]
    sw=order=='swap' or order=='mix' and {'brk':c and n>0,'cont':n%2==1,'cont2':n%2==1,'inplace':bool(c)}.get(step,not c)
    return (4*16+5) if sw else 5*16+4
DRV='''#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <stdbool.h>
#include "l.h"
static long k,at,live;static int on;
void*__real_malloc(size_t);void*__real_calloc(size_t,size_t);void __real_free(void*);
void*__wrap_malloc(size_t n){if(on&&++k==at)return 0;void*p=__real_malloc(n);if(on&&p)live++;return p;}
void*__wrap_calloc(size_t n,size_t m){if(on&&++k==at)return 0;void*p=__real_calloc(n,m);if(on&&p)live++;return p;}
void __wrap_free(void*p){if(on&&p)live--;__real_free(p);}
int main(void){for(int c=0;c<2;c++)for(int n=0;n<4;n++)for(int d=0;d<2;d++)for(at=0;at<7;at++){k=0;live=0;on=1;unsigned long r=go(c,(size_t)n,4,d);on=0;printf("%d %d %d %ld %lu %ld\\n",c,n,d,at,r,live);}}
'''
def one(z):
    x,s=z
    with tempfile.TemporaryDirectory() as D:
        open(D+'/a.nl','w').write(s); p=subprocess.run([N,'--check','a.nl'],cwd=D,capture_output=True,text=True); m=re.search(r'a\.nl:(\d+):(\d+).*?\[([A-Z0-9-]+)\]: ?(.*)',p.stderr)
        if p.returncode:
            near=s.split('\n')[int(m[1])-1][max(0,int(m[2])-30):int(m[2])+50] if m else p.stderr[:200]
            return x,(m[3] if m else str(p.returncode)),'',near
        q=subprocess.run([N,'--emit-c-library','l','a.nl'],cwd=D,capture_output=True,text=True)
        if q.returncode: return x,'ok','NO C',q.stderr[:150]
        if x[0]=='wrong': return x,'ok','',''
        open(D+'/m.c','w').write(DRV); c=subprocess.run('gcc -std=gnu17 -O0 -w -fsanitize=address,undefined -fno-sanitize-recover=all -Wl,--wrap=malloc,--wrap=calloc,--wrap=free -I. m.c l*.c -o m && ./m',shell=True,cwd=D,capture_output=True,text=True)
        if c.returncode: return x,'ok','RAN BADLY',c.stderr[:300]
        for l in c.stdout.split('\n'):
            if l:
                t=[*map(int,l.split())]
                if t[5] or t[4] not in(model(x,*t[:3]),99,*((5,) if x[3][:5]=='1cont' and t[3] else())) or (t[3]==0 and t[4]==99): return x,'ok','WRONG VALUE',l
        return x,'ok','ran',''
if __name__=='__main__':
    A=sys.argv[1:]; L=list(every()); print('programs',len(L),collections.Counter(x[0] for x,_ in L),'sha256',hashlib.sha256('\0'.join(s for _,s in L).encode()).hexdigest())
    if '--ids' in A or not A:
        for k,v in NOT.items(): print('not tried,',k+':','; '.join(v))
        sys.exit()
    if '--write' in A: d=pathlib.Path(A[A.index('--write')+1]); d.mkdir(parents=True,exist_ok=True); [(d/('.'.join(x)+'.nl')).write_text(s) for x,s in L]; sys.exit()
    N=os.path.abspath(A[0]); R=[*ThreadPoolExecutor(4).map(one,L)]; C=collections.Counter
    ALL=[*STEPS,*('1'+p for p in PICKS)]; print('| kind, field | '+' | '.join(ALL)+' |   right accepted/right, wrong accepted/wrong'); print('|---'*(len(ALL)+1)+'|')
    for kind in('ptr','heap'):
        for f in FIELDS:
            o=[]
            for st in ALL:
                r=[y for y in R if y[0][1:4]==(kind,f,st)]; g=[y for y in r if y[0][0]=='right']; w=[y for y in r if y[0][0]=='wrong']; o.append(f"{sum(y[1]=='ok' for y in g)}/{len(g)} {sum(y[1]=='ok' for y in w)}/{len(w)}" if r else '-')
            if set(o)!={'-'}: print(f'| {kind} {f} | '+' | '.join(o)+' |')
    print('right accepted, by run',C(y[2] for y in R if y[0][0]=='right' and y[1]=='ok'),[y for y in R if y[2] not in('','ran')][:4])
    print('RIGHT REFUSED',C((y[0][1],y[0][2],y[0][3],y[1]) for y in R if y[0][0]=='right' and y[1]!='ok').most_common(40))
    print('WRONG ACCEPTED',[y[0] for y in R if y[0][0]=='wrong' and y[1]=='ok']); print('wrong refused with',C((y[0][2],y[1]) for y in R if y[0][0]=='wrong').most_common(60))
    if '--all' in A: [print(*y) for y in R if y[1]!='ok' and (y[0][0]=='right' or '--wrong' in A)]
