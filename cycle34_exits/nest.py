"""nest.py SEED N BASE CAND : random trees of IF, MATCH, allocation MATCH and return whose leaves hand on, rebuild, change, make or drop an owner.
The ptr owner has to get the answer of the HeapArray owner (as refused or accepted), and --check the answer of the C."""
import sys,random,collections,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import exits as X
from concurrent.futures import ThreadPoolExecutor
EA,EB=X.EA,X.EB
P0='let Keep { at, mem, life } = %s; '; PZ='Keep { at: %s, mem: mem, life: %s }'; DEL='let g9 = loan_exclusive_read(life) { |w| destroy(at, w) }; '; INI='let n9 = loan_read(%s) { |w| initialize(%s, Page { no: u8(%d) }, w) }; '
def ops(kind,op,x,n):
    if kind=='heap': return {'part':f'let Keep {{ data, no }} = {x}; Keep {{ data: data, no: no }}'}.get(op,f'let Keep {{ data, no }} = {x}; Keep {{ data: data, no: u8({n}) }}')
    if op=='part': return P0%x+PZ%('at','life')
    if op=='chg': return P0%x+f'loan_read(life) {{ |s| let w9 = ref_from_ptr(write, at, s); store(w9@no, u8({n})) }}; '+PZ%('at','life')
    if op=='slot': return P0%x+DEL+INI%('life','g9',n)+PZ%('n9','life')
    return P0%x+DEL+'let r9 = erase_slot<Page>(g9); finalize_domain(life); let l9 = lifetime_domain(); let p9 = into_slot<Page>(r9); '+INI%('l9','p9',n)+PZ%('n9','l9')
KIND='heap'
def leaf(r,res,two,fn):
    k=r.choice(['a','b','new','none','new','b2'] if two else ['a','none','new'])
    v={'a':(EB if two else '')+'RES(a)','b':EA+'RES(b)','b2':EA+'let b3 = same(b); RES(b3)','new':EA+(EB if two else '')+f'open(u8({r.randrange(5,9)}))','none':EA+(EB if two else '')+'Slot::Empty'}[k]
    v=v.replace('RES','Slot::Full')
    o=r.choice(['','','part','chg','slot','dom']); n9=r.randrange(1,50)
    if o and os.environ.get('OPS') and k in 'ab': i=v.rfind('Slot::Full('); v=v[:i]+'let k9 = { '+ops(KIND,o,v[i+11:-1],n9)+' }; Slot::Full(k9)'
    if r.random()<.04: v=v.replace(EA,'',1) # a wrong one
    if fn=='brk' or fn and r.random()<.25:
        i=v.rfind('; ')+2 if '; ' in v else 0; v=v[:i]+(('return ' if os.environ.get('BRK')=='2' and r.random()<.4 else 'break ') if fn=='brk' else 'return ')+v[i:]+';'
    if fn=='brk' and r.random()<.2: v='if (i < u8(3)) { continue(i + u8(1)); } else { unit }; '+v
    return v
def tree(r,d,two,fn):
    if d==0 or r.random()<.2: return leaf(r,0,two,fn)
    a,b=tree(r,d-1,two,fn),tree(r,d-1,two,fn); k=r.randrange(6); n=r.randrange(1,99); c=r.choice('cd')
    t={0:f'if ({c}) {{ {a} }} else {{ {b} }}',1:f'match side({c}) {{ Left => {{ {a} }}, Right => {{ {b} }}, }}',2:X.TRY%(a,b),3:X.O%(a,b),
       4:f'match three(c, d) {{ One => {{ {a} }}, Two => {{ {b} }}, Other => {{ {tree(r,d-1,two,fn)} }}, }}',5:f'if ({c}) {{ {a} }} else {{ {b} }}'}[k]
    if fn!='brk' and r.random()<.3 and not t.rstrip().endswith(';'): t=f'let j{n} = {t}; '+r.choice([f'j{n}',f'pass(j{n})',f'if (d) {{ j{n} }} else {{ let q{n} = close(j{n}); Slot::Empty }}'])
    return t
def make(seed,kind='heap'):
    global KIND; KIND=kind
    r=random.Random(seed); two=r.random()<.6; fn=r.random()<.6 if not os.environ.get('BRK') else 'brk'; body=tree(r,r.choice([1,2,2,3]),two,fn); dom=(X.TWO if two else X.ONE)
    if not two and os.environ.get('OPS') and r.random()<.5:
        body='match s { Empty => { %s }, Full(a) => { %s }, }'%(('break ' if fn=='brk' else '')+r.choice(['Slot::Empty','open(u8(9))'])+(';' if fn=='brk' else ''),body)
        if fn=='brk': body=f'loop (i = u8(0)) {{ {body} }}'
        if fn and os.environ.get('BRK')!='1': return f'fn f(s: Slot, c: bool, d: bool) -> Slot {{ {body} }}\n','let r = f(open(u8(2)), c, d); close(r)'
        return '',f'let s = open(u8(2)); let r = {body}; close(r)'
    if fn=='brk':
        body=f'loop (i = u8(0)) {{ {body} }}'; return ('',dom%f'let r = {body}; close(r)') if r.random()<.5 and os.environ['BRK']!='2' else (f'fn f({"a: Keep, b: Keep" if two else "a: Keep"}, c: bool, d: bool) -> Slot {{ {body} }}\n',dom%f'let r = f({"a, b" if two else "a"}, c, d); close(r)')
    if fn: return f'fn f({"a: Keep, b: Keep" if two else "a: Keep"}, c: bool, d: bool) -> Slot {{ {body} }}\n',dom%f'let r = f({"a, b" if two else "a"}, c, d); close(r)'
    return '',dom%f'let r = {body}; close(r)'
if __name__=='__main__':
    s,n=int(sys.argv[1]),int(sys.argv[2]); K=sys.argv[3:]; native=os.environ.get('RUN')
    J=[(k,i,kind) for i in range(s,s+n) for k in K for kind in('heap','ptr')]
    T={(i,kind):X.text(kind,*make(i,kind)) for i in range(s,s+n) for kind in('heap','ptr')}
    def one(j): return X.run(j[0],T[j[1],j[2]],native and j[0]==K[-1])
    with ThreadPoolExecutor(4) as pool: R=dict(zip(J,pool.map(one,J)))
    c={k:collections.Counter() for k in K}; bad=[]
    for i in range(s,s+n):
        for k in K:
            h,p=R[k,i,'heap'],R[k,i,'ptr']; f=lambda r:'yes' if r[:2]==(0,0) else 'CHECKONLY' if r[0]==0 else 'no'
            c[k][f'heap {f(h)} ptr {f(p)}']+=1
            if k==K[-1]:
                if f(h)!=f(p) or 'CHECKONLY' in(f(h),f(p)): bad.append((i,f(h),h[2],f(p),p[2]))
                if native and p[3] and (h[3] and h[3]!=p[3] or 'B' in (h[3]+p[3])[:1]): bad.append((i,'RUN',h[3][:150],p[3][:150]))
    for k in K: print(k,dict(c[k]))
    if os.environ.get('SHOW'): print(T[bad[0][0],'ptr'][-1500:] if bad else '')
    for b in [x for x in bad if x[1]!='no' or x[3]!='yes'][:25]: print(b)
