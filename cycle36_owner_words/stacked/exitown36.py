"""持ち主を受け取って返す（か1人を終える）関数の、出口を軸にした総当たり（#2596、順2の前。T 8308132076 の見落としを受けて作った）。
呼ぶ前のlink 2（None、r） × 関数の中：先の操作 3 × 出口の形 9（腕、途中のreturn、else側のreturn、くり返しのbreak、continue、くり返しの中のreturn、linkだけを替える下の関数の中で途中のreturn、else側のreturn、break）× 早い道の操作 6 × 後の操作 6 × r を終えるか 2
× 書き方 2（その場、下の関数）× 包む関数 3（無し、呼ぶだけ、呼んだ後にする事も中でする） × 呼んだ後にする事 7（何も、先へ関数が書く、先へその場で書く、もう1度呼ぶ、置く2つ、先を読む）× 見る物 4。
正解は c の2通りを、linkと番号と生き死にだけの小さなまねで出す。
usage: exitown36.py 基準 候補 [本体なし…] [-nN]    exitown36.py show 番号"""
import sys,itertools,collections
from concurrent.futures import ThreadPoolExecutor
import endlink36 as E
OP=E.OP
H=E.H+'''fn setk(p: ptr<N>, v: u8, s: ref<read,LifetimeDomain>) -> unit { let w = ref_from_ptr(write, p, s); store(w@k, v) }
'''
OPS=['','lN','lR','lQ','r9','q9']
FORMS=['腕','return','elseでreturn','break','continue','くり返しでreturn','下でreturn','下のelseでreturn','下でbreak']
AFTER=['何も','関数で書く','その場で書く','もう1度','Noneを置く','qを置く','先を読む']
OBS=['qの番号','rの番号','先の番号','Noneで番号']
def cases(): return itertools.product('NR',['','lR','q2'],FORMS,OPS,OPS,(0,1),('put','その場'),(0,1,2),AFTER,OBS)
def text(x):
    init,pre,form,a,b,end,how,wrap,after,ob=x; n=[0]
    def op(o,d='d'):
        if not o: return ''
        n[0]+=1; i=n[0]
        if o[0]=='l': v=E.V[o[1]]; return f'loan_read({d}) {{ |t| put(q, {v}, t) }}; ' if how=='put' else f'loan_read({d}) {{ |t| let w{i} = ref_from_ptr(write, q, t); store(w{i}@next, {v}) }}; '
        p,v=o; return f'loan_read({d}) {{ |t| setk({p}, u8({v}), t) }}; ' if how=='put' else f'loan_read({d}) {{ |t| let w{i} = ref_from_ptr(write, {p}, t); store(w{i}@k, u8({v})) }}; '
    R='One' if end else 'Two'
    def out():
        n[0]+=1
        return ('let g = end(r, a, d); ' if how=='put' else 'let e = loan_exclusive_read(d) { |w| destroy(r, w) }; deallocate(a, erase_slot<N>(e)); let g = d; ','One { q: q, b: b, d: g }') if end else ('','Two { r: r, q: q, a: a, b: b, d: d }')
    def ret(): s,v=out(); return f'{s}return {v}; '
    s=op(pre)
    if form=='腕': s+=f'if (c) {{ {op(a)}unit }} else {{ {op(b)}unit }}; '
    elif form=='return': s+=f'if (c) {{ {op(a)}{ret()}}} else {{ unit }}; {op(b)}'
    elif form=='elseでreturn': s+=f'if (c) {{ unit }} else {{ {op(a)}{ret()}}}; {op(b)}'
    elif form=='break': s+=f'let j = loop (i = u8(0)) {{ if (c) {{ {op(a)}break i; }} else {{ unit }}; if (i < u8(2)) {{ {op(b)}continue(i + u8(1)); }} else {{ break i; }} }}; '
    elif form=='continue': s+=f'let j = loop (i = u8(0)) {{ if (i < u8(2)) {{ if (c) {{ {op(a)}continue(i + u8(1)); }} else {{ unit }}; {op(b)}continue(i + u8(1)); }} else {{ break i; }} }}; '
    elif form[0]=='下':
        def lo(o):
            if not o: return ''
            if o[0]=='l': return f'put(q, {E.V[o[1]]}, s); ' if how=='put' else f'{{ let w = ref_from_ptr(write, q, s); store(w@next, {E.V[o[1]]}) }}; '
            return f'setk({o[0]}, u8({o[1]}), s); ' if how=='put' else f'{{ let w = ref_from_ptr(write, {o[0]}, s); store(w@k, u8({o[1]})) }}; '
        z={'下でreturn':f'if (c) {{ {lo(a)}return unit; }} else {{ unit }}; {lo(b)}unit','下のelseでreturn':f'if (c) {{ unit }} else {{ {lo(a)}return unit; }}; {lo(b)}unit',
           '下でbreak':f'let j = loop (i = u8(0)) {{ if (c) {{ {lo(a)}break i; }} else {{ unit }}; if (i < u8(2)) {{ {lo(b)}continue(i + u8(1)); }} else {{ break i; }} }}; unit'}[form]
        low=f'fn set(r: ptr<N>, q: ptr<N>, c: bool, s: ref<read,LifetimeDomain>) -> unit {{ {z} }}\n'; s+='loan_read(d) { |t| set(r, q, c, t) }; '
    else: s+=f'let j = loop (i = u8(0)) {{ if (i < u8(2)) {{ if (c) {{ {op(a)}{ret()}}} else {{ unit }}; {op(b)}continue(i + u8(1)); }} else {{ break i; }} }}; '
    z,v=out(); F=(low if form[0]=='下' else '')+f'fn f(o: Two, c: bool) -> {R} {{ let Two {{ r, q, a, b, d }} = o; {s}{z}{v} }}\n'
    if wrap==1: F+=f'fn h(o: Two, c: bool) -> {R} {{ f(o, c) }}\n'
    g='h' if wrap else 'f'; un='One { q, b, d }' if end else 'Two { r, q, a, b, d }'
    call=f'{g}(Two {{ r: r0, q: q0, a: a0, b: b0, d: d0 }}, c)'
    if after=='もう1度' and not end and wrap<2: call=f'{g}({call}, c)'
    # まね
    def run(st,c):
        def do(o):
            if not o: return
            if o[0]=='l': st['l']=o[1]
            else: st[o[0]]=int(o[1])
        do(pre)
        if form in('腕','break','continue','くり返しでreturn','下でbreak'): do(a if c else b)
        elif form in('return','下でreturn'): do(a if c else b)
        else: do(b if c else a)
        if end: st['alive']=False
    bad=False
    for c in(True,False):
        st=dict(l=init,r=1,q=1,alive=True); run(st,c)
        def follow(w):
            global_bad=False
            if st['l']=='R' and not st['alive']: return True
            if w and st['l']!='N': st[st['l'].lower()]=9
            return False
        if after in('関数で書く','その場で書く'): bad|=follow(1)
        elif after=='先を読む': bad|=follow(0)
        elif after=='もう1度' and not end: run(st,c)
        elif after=='Noneを置く': st['l']='N'
        elif after=='qを置く': st['l']='Q'
        if ob=='qの番号': bad|=st['q']>3
        elif ob=='rの番号': bad|=(st['r']>3 if st['alive'] else False)
        elif ob=='先の番号':
            if st['l']!='N': bad|=(st['l']=='R' and not st['alive']) or st[st['l'].lower()]>3
        else: bad|=st['l']!='N'
    nxt='let m{0} = loan_read(d) {{ |t| let w = ref_from_ptr(read, q, t); read(w@next) }}; '
    A={'何も':'','関数で書く':nxt.format(1)+'match m1 { None => { unit }, Some(z) => { loan_read(d) { |t| setk(z, u8(9), t) } }, }; ',
       'その場で書く':nxt.format(1)+'match m1 { None => { unit }, Some(z) => { loan_read(d) { |t| let w = ref_from_ptr(write, z, t); store(w@k, u8(9)) } }, }; ',
       '先を読む':nxt.format(1)+'match m1 { None => { unit }, Some(z) => { let y1 = loan_read(d) { |t| let w = ref_from_ptr(read, z, t); read(w@k) }; unit }, }; ',
       'もう1度':'',
       'Noneを置く':f'loan_read(d) {{ |t| put(q, {E.V["N"]}, t) }}; ','qを置く':f'loan_read(d) {{ |t| put(q, {E.V["Q"]}, t) }}; '}[after]
    if wrap==2:
        inner='f(f(o, c), c)' if after=='もう1度' and not end else 'f(o, c)'
        F+=f'fn h(o: Two, c: bool) -> {R} {{ let {un} = {inner}; {A}{un.replace("{ r, q, a, b, d }","{ r: r, q: q, a: a, b: b, d: d }").replace("{ q, b, d }","{ q: q, b: b, d: d }")} }}\n'; A=''
    ix=lambda v:f'let tt = Array<u8,4> {{ u8(1), u8(2), u8(3), u8(4) }}; let zz = loan_read(tt) {{ |s| read(element(array_span(s), usize({v}))) }}; '
    rk=lambda p:f'let y = loan_read(d) {{ |t| let w = ref_from_ptr(read, {p}, t); read(w@k) }}; '
    O={'qの番号':rk('q')+ix('y'),'rの番号':'' if end else rk('r')+ix('y'),
       '先の番号':nxt.format(2)+'let y = match m2 { None => { u8(1) }, Some(z) => { loan_read(d) { |t| let w = ref_from_ptr(read, z, t); read(w@k) } }, }; '+ix('y'),
       'Noneで番号':nxt.format(2)+'let y = match m2 { None => { u8(1) }, Some(z) => { u8(9) }, }; '+ix('y')}[ob]
    fin=('' if end else 'let er = loan_exclusive_read(d) { |w| destroy(r, w) }; deallocate(a, erase_slot<N>(er)); ')+'let eq = loan_exclusive_read(d) { |w| destroy(q, w) }; deallocate(b, erase_slot<N>(eq)); finalize_domain(d)'
    M=f'''fn use_it(g: OneBacking, j: OneBacking, c: bool) -> unit {{ let OneBacking {{ allocation: a0, raw: x0 }} = g; let OneBacking {{ allocation: b0, raw: y0 }} = j; let d0 = lifetime_domain(); let s0 = into_slot<N>(x0); let u0 = into_slot<N>(y0);
 let r0 = loan_read(d0) {{ |t| initialize(s0, N {{ k: u8(1), next: {OP}::None }}, t) }}; let q0 = loan_read(d0) {{ |t| initialize(u0, N {{ k: u8(1), next: {OP}::{'Some(r0)' if init=='R' else 'None'} }}, t) }};
 let {un} = {call}; {A}{O}{fin} }}
fn main() -> unit {{ match try_allocate_one<N>() {{ None => {{ unit }}, Some(g) => {{ match try_allocate_one<N>() {{ None => {{ let OneBacking {{ allocation, raw }} = g; deallocate(allocation, raw) }}, Some(j) => {{ use_it(g, j, true) }}, }} }}, }} }}
'''
    return not bad,H+F+M
if __name__=='__main__':
    L=list(cases())
    if sys.argv[1]=='show': x=L[int(sys.argv[2])]; ok,t=text(x); print('//',ok,x); print(t); sys.exit()
    n=1; B=[]
    for a in sys.argv[1:]:
        if a.startswith('-n'): n=int(a[2:])
        else: B.append(a)
    C=collections.Counter(); ex=collections.defaultdict(list); I=range(0,len(L),n); nb=0
    def one(i): ok,t=text(L[i]); return i,ok,[E.run(b,t) for b in B]
    with ThreadPoolExecutor(4) as e:
        for i,ok,r in e.map(one,I):
            nb+=not ok
            for j,a in enumerate(r):
                C['良' if ok else '悪',j,a]+=1
                if a=='ok' and not ok: ex['!!! 誤受理',j].append(i)
                if j and ok and a!='ok' and r[0]=='ok': ex['失う良',j,a].append(i)
                if j and ok and a=='ok' and r[0]!='ok': ex['新しい良',j].append(i)
    print(len(L),'本の中の',len(I),'本、悪',nb)
    for k,v in sorted(C.items(),key=str): print(*k,v)
    for k,v in ex.items(): print(*k,len(v),v[:5])
