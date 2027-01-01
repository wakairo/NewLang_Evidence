"""beside.py NEW OLD [--run]: one owner k that stands outside a choice about something else, and that the arms give back (#2669 issuecomment-8274720353): `--check` and C must agree.
  kind  ptr | heap;  k  full, empty: its tag is known | open: not known | if: made by an `if`
  choice  if | tag | alloc (match on a new sum that owns) | raw (match on try_allocate_one) | buf (match on try_heap_array);  A, B  keep (k itself), fn (through a function), open (opened, built again), drop (ended, Empty)
  where  here | fn (a function gets k, the choice is its whole body) | let (the same, named first);  cond  var | const;  around  one | twice (done again with its result) | loop (every round)
Wrong ones: leak (an arm forgets k), ended (an arm ends k and gives it back)."""
import itertools,rewrite as W,carried
def make(a,f=None):
    kind,k,choice,A,B,where,cond,around=a; P=kind=='ptr'; c='c' if cond=='var' else 'true'
    def give(o,s,x):
        if f=='leak' and s=='A': return 'Slot::Empty'
        if f=='ended' and s=='A': return f'let g{s} = close({x}); {x}'
        if o=='keep': return x
        if o=='fn': return f'pass({x})'
        if o=='drop': return f'let g{s} = close({x}); Slot::Empty'
        return f'match {x} {{ Empty => {{ Slot::Empty }}, Full(y{s}) => {{ Slot::Full(y{s}) }}, }}'
    def pick(x,c):
        a,b=give(A,'A',x),give(B,'B',x)
        if choice=='if': return f'if ({c}) {{ {a} }} else {{ {b} }}'
        if choice=='tag': return f'match if ({c}) {{ Side::Left }} else {{ Side::Right }} {{ Left => {{ {a} }}, Right => {{ {b} }}, }}'
        if choice=='alloc': return f'match open(u8(2)) {{ Empty => {{ {a} }}, Full(o) => {{ let u = end(o); {b} }}, }}'
        if choice=='raw': return f'match try_allocate_one<Page>() {{ None => {{ {a} }}, Some(o) => {{ let OneBacking {{ allocation: om, raw: ow }} = o; deallocate(om, ow); {b} }}, }}'
        return f'match try_heap_array<u8>(usize(2)) {{ None => {{ {a} }}, Some(o) => {{ release_heap(o); {b} }}, }}'
    fn='' if where=='here' else f'fn mid(s: Slot, q: bool) -> Slot {{ {pick("s","q") if where=="fn" else "let m = "+pick("s","q")+"; m"} }}\n'
    step=lambda x:pick(x,c) if where=='here' else f'mid({x}, {c})'
    if around=='loop': core=f'let r = loop (l = k, i = usize(0)) {{ if (i >= n % usize(3)) {{ break l; }} else {{ unit }}; let m = {step("l")}; continue(m, i + usize(1)); }}; usize(close(r))'
    elif around=='twice': core=f'let k1 = {step("k")}; let r = {step("k1")}; usize(close(r))'
    else: core=f'let r = {step("k")}; usize(close(r))'
    if k=='empty': body='let k = Slot::Empty; '+core
    elif k=='open': body='let k = open(u8(5)); '+core
    elif k=='if': body='let k = if (n > usize(1)) { open(u8(5)) } else { Slot::Empty }; '+core
    else: body=f'match open(u8(5)) {{ Empty => {{ usize(0) }}, Full(z) => {{ let k = Slot::Full(z); {core} }}, }}'
    def run(c,n,fail):
        al=0; v=None; extra=choice in('alloc','raw','buf')
        if k in('open','full') or k=='if' and n>1:
            al+=1; v=None if fail==al else 5
            if k=='full' and v is None: return 0,al
        for i in range({'one':1,'twice':2,'loop':n%3}[around]):
            left=bool(c) or cond=='const'
            if extra: al+=1; left=fail==al
            if (A if left else B)=='drop': v=None
        return v or 0,al
    head=(W.PTR if P else W.HEAP)+('' if P else 'struct Page { no: u8 }\n')
    return head+W.COMMON+fn+f'export(c) fn go(c: bool, n: usize) -> usize {{\n    {body}\n}}\n',run
def every():
    for a in itertools.product(('ptr','heap'),('full','empty','open','if'),('if','tag','alloc','raw','buf'),('keep','fn','open','drop'),('keep','fn','open','drop'),('here','fn','let'),('var','const'),('one','twice','loop')):
        kind,k,choice,A,B,where,cond,around=a
        if cond=='const' and choice in('alloc','raw','buf') or A=='drop'==B or 'drop' in(A,B) and around=='twice' and where!='here' or kind=='heap' and around=='loop' or (A,B) in(('fn','keep'),('open','keep'),('open','fn'),('drop','fn'),('drop','open')): continue
        yield a,None
        if A=='keep'==B and cond=='var' and k in('full','open') and around!='twice':
            yield a,'leak'; yield a,'ended'
if __name__=='__main__': carried.main(make,every,('ptr','heap'),8)
