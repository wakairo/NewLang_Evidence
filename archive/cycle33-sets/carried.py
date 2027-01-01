"""carried.py NEW OLD [--run]: one owner that a loop carries, handed on by both arms of a choice in every round (#2669, issuecomment-8273515518): the axis that table.py lacks.
  kind    ptr (a loop parameter that holds a HeapArray is refused by every version: HEAP-ARRAY-LOOP-PARAMETER);  carry  full, empty: a sum that starts so | struct
  A, B    what the two arms do: keep (l itself), fn (through a function), open (opened and built again), chg (content written), again, slot, dom (ptr only), end (ended; the sum is then Empty)
  join    if | tag (match on a choice) | in (the `if` stands in the arm of the match of l);  cond  var | round (i == 1) | const;  where  here | fn (one round is a function, the choice is its whole body) | let (the same, named first)
Wrong ones: leak (an arm forgets the owner), ended (it hands on an ended one), stale (it hands on the ptr from before `again`). n % 4 rounds; the truth is computed here."""
import sys,os,re,itertools,pathlib,subprocess,tempfile,collections,hashlib
from concurrent.futures import ThreadPoolExecutor
H=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(H)); import rewrite as W, measure as M; from table import MAIN
OPS=('keep','fn','open','chg','again','slot','dom','end')
def make(a,f=None):
    kind,carry,A,B,join,cond,where=a; S=carry!='struct'; T='Slot' if S else 'Keep'; P=kind=='ptr'
    def op(o,v,x,s):   # x is an opened Keep; the text gives a T
        w=lambda k:f'Slot::Full({k})' if S else k
        if o=='keep': return w(x)
        if o=='fn': return w(f'passk({x})')
        if o=='end': return f'let g{s} = end({x}); Slot::Empty'
        if not P:
            t=f'let Keep {{ data: d{s}, no: k{s} }} = {x}; '
            return t+w(f'Keep {{ data: d{s}, no: {f"u8({v})" if o=="chg" else f"k{s}"} }}') if f is None or s=='B' else t+('release_heap(d%s); '%s+w(f'Keep {{ data: d{s}, no: k{s} }}') if f=='ended' else 'Slot::Empty')
        t=f'let Keep {{ at: a{s}, mem: m{s}, life: l{s} }} = {x}; '; at,life=f'a{s}',f'l{s}'
        if f=='leak' and s=='A': return t+'Slot::Empty'
        if f=='ended' and s=='A': return t+f'let y{s} = end(Keep {{ at: {at}, mem: m{s}, life: {life} }}); '+w(f'Keep {{ at: {at}, mem: m{s}, life: {life} }}')
        if o=='chg': t+=f'loan_read({life}) {{ |s| let w = ref_from_ptr(write, {at}, s); store(w@no, u8({v})) }}; '
        if o in('again','slot','dom'):
            t+=f'let e{s} = loan_exclusive_read({life}) {{ |x1| destroy({at}, x1) }}; '; slot=f'e{s}'
            if o!='again': t+=f'let r{s} = erase_slot<Page>(e{s}); '+(f'finalize_domain({life}); let n{s}l = lifetime_domain(); ' if o=='dom' else '')+f'let p{s} = into_slot<Page>(r{s}); '; slot=f'p{s}'
            if o=='dom': life=f'n{s}l'
            t+=f'let n{s} = loan_read({life}) {{ |s| initialize({slot}, Page {{ no: u8({v}) }}, s) }}; '; at=f'n{s}' if f!='stale' else at
        return t+w(f'Keep {{ at: {at}, mem: m{s}, life: {life} }}')
    def arm(o,v,s):
        if not S: return op(o,v,'l',s)
        if f is None and o=='keep': return 'l'
        if f is None and o=='fn': return 'pass(l)'
        return f'match l {{ Empty => {{ Slot::Empty }}, Full(z) => {{ {op(o,v,"z",s)} }}, }}'
    c={'var':'c','round':'i == usize(1)','const':'true'}[cond]; cc='q' if where!='here' else c
    if join=='in': t=f'match l {{ Empty => {{ Slot::Empty }}, Full(z) => {{ if ({cc}) {{ {op(A,30,"z","A")} }} else {{ {op(B,31,"z","B")} }} }}, }}'
    elif join=='tag': t=f'match if ({cc}) {{ Side::Left }} else {{ Side::Right }} {{ Left => {{ {arm(A,30,"A")} }}, Right => {{ {arm(B,31,"B")} }}, }}'
    else: t=f'if ({cc}) {{ {arm(A,30,"A")} }} else {{ {arm(B,31,"B")} }}'
    fn=f'fn passk(k: Keep) -> Keep {{ k }}\n'+(f'fn round(l: {T}, q: bool) -> {T} {{ {t} }}\n' if where=='fn' else f'fn round(l: {T}, q: bool) -> {T} {{ let m = {t}; m }}\n' if where=='let' else ''); step=f'round(l, {c})' if where!='here' else t
    lp=lambda x:f'let r = loop (l = {x}, i = usize(0)) {{ if (i >= n % usize(4)) {{ break l; }} else {{ unit }}; let m = {step}; continue(m, i + usize(1)); }}; usize({"close" if S else "end"}(r))'
    body=lp('open(u8(5))') if carry=='full' else lp('Slot::Empty') if carry=='empty' else f'match open(u8(5)) {{ Empty => {{ usize(0) }}, Full(z0) => {{ {lp("z0")} }}, }}'
    def run(c,n,fail):
        al=0 if carry=='empty' else 1; v=None if carry=='empty' or fail==1 else 5
        for i in range(n%4):
            if v is None: break
            left={'var':bool(c),'round':i==1,'const':True}[cond]; o,w=(A,30) if left else (B,31)
            v=None if o=='end' else v if o in('keep','fn','open') else w
        return v or 0,al
    return (W.PTR if P else W.HEAP)+W.COMMON+fn+f'export(c) fn go(c: bool, n: usize) -> usize {{\n    {body}\n}}\n',run
def every():
    for a in itertools.product(('ptr',),('full','empty','struct'),OPS,('keep','fn','open','chg'),('if','tag','in'),('var','round','const'),('here','fn','let')):
        kind,carry,A,B,join,cond,where=a
        if kind=='heap' and A in('again','slot','dom') or carry=='struct' and ('end' in(A,B) or join=='in'): continue
        yield a,None
        if cond=='const' or B!='open' or carry=='empty': continue
        if A=='open' and carry!='struct': yield a,'leak'
        if A=='open': yield a,'ended'
        if A in('again','slot','dom') and kind=='ptr': yield a,'stale'
def one(j):
    N,O,a,f,go=j; t,model=MK(a,f)
    with tempfile.TemporaryDirectory() as d:
        d=pathlib.Path(d); (d/'a.nl').write_text(t); (d/'m.nl').write_text(t.replace('export(c) fn','fn')+MAIN); R=[]
        for c in(O,N):
            for e in(['--check','a.nl'],['--emit-c-library','l','a.nl'],['--check','m.nl'],['--emit-c17-to','p.c','m.nl']):
                p=subprocess.run([c,*e],cwd=d,capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',p.stderr+p.stdout); R.append('ok' if p.returncode==0 else m[1] if m else f'exit {p.returncode}')
        return '.'.join(a+((f,) if f else ())),a,f,R[:4],R[4:],M.native(d,model,False) if go and not f and R[5]=='ok' else '-'
def main(make,every,kinds,axes):
    global MK; MK=make; go='--run' in sys.argv; N,O=[os.path.abspath(x) for x in sys.argv[1:] if x[:2]!='--']; C=collections.Counter; L=list(every()); print('right',sum(not f for _,f in L),'wrong',sum(bool(f) for _,f in L),'sha256',hashlib.sha256(''.join(make(*x)[0] for x in L).encode()).hexdigest())
    with ThreadPoolExecutor(4) as x: T=list(x.map(one,[(N,O,a,f,go) for a,f in L]))
    G=[t for t in T if not t[2]]; B=[t for t in T if t[2]]
    for k in kinds: g=[t for t in G if t[1][0]==k]; print(k,len(g),'accepted by --check, library C, --check with main, C with main: OLD',[sum(t[3][i]=='ok' for t in g) for i in range(4)],'NEW',[sum(t[4][i]=='ok' for t in g) for i in range(4)],'LOST',[sum(t[3][i]=='ok'!=t[4][i] for t in g) for i in range(4)])
    lost=[t for t in G if any(x=='ok'!=y for x,y in zip(t[3],t[4]))]; print('LOST',len(lost),[(t[0],[y for x,y in zip(t[3],t[4]) if x=='ok'!=y][0]) for t in lost[:8]]); [print('  lost by',i,dict(C(t[1][i] for t in lost))) for i in range(1,axes) if lost]
    print('WRONG ACCEPTED NEW',[t[0] for t in B if 'ok' in t[4]],'OLD',sum('ok' in t[3] for t in B),C(t[4][0] for t in B).most_common(5)); print('check and C differ: NEW',sum((t[4][0]=='ok')!=(t[4][1]=='ok') or (t[4][2]=='ok')!=(t[4][3]=='ok') for t in T),'OLD',sum((t[3][0]=='ok')!=(t[3][1]=='ok') or (t[3][2]=='ok')!=(t[3][3]=='ok') for t in T))
    df=lambda r:(r[0]=='ok')!=(r[1]=='ok') or (r[2]=='ok')!=(r[3]=='ok'); print('  new differences',[(t[0],t[4][1]) for t in T if df(t[4]) and not df(t[3])][:12])
    no=[t for t in G if t[4][0]!='ok']; print('right, refused by NEW',C((t[1][0],t[4][0]) for t in no).most_common(8)); [print('  by',i,dict(C(t[1][i] for t in no))) for i in range(1,axes)]
    print('run',C(t[5][:5] for t in G),[(t[0],t[5][:200]) for t in G if t[5][:5] not in('-','right')][:3])
if __name__=='__main__': main(make,every,('ptr',),7)
