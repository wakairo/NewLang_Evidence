"""exits.py NEW [OLD] [--run [K]] | --list: a choice in which one way leaves (return, break, continue) and the other goes on, with an owner at hand (#2678).
One MEANING is a combination of: kind ptr | heap;  exit  return | loop-return | break | continue;  by  if | tag (match on a choice) | alloc (the exit when an allocation fails) | own (the exit when the owner's own sum is Empty);
  carry  sum | struct;  X (the way out) and Y (the way on)  keep, chg (content written), new (ended, another opened), end (ended; Empty), two (two owners: each way ends the other one);
  cond  var | round (i == 1) | true | false | guard (n >= 8, and the way on reads an array of 8 at n: the exit leaves a fact).
It is written in several SPELLINGS: early (exit, then the rest), both (both ways leave), else (the rest stands in the else, its value after it), not (the condition turned round), value (no early exit: the choice gives a value), let (the same, named).
Lines: every meaning has one answer for all spellings; what heap accepts ptr accepts; no wrong one is accepted; what is accepted becomes C and runs right (every allocation failing in turn).
heap cannot be carried by a loop in any version (HEAP-ARRAY-LOOP-PARAMETER), so the same programs also stand with a third kind, num, that owns nothing: it shows that the text and its truth are right.
Wrong ones: leak-exit, leak-rest, twice (ended and handed on), guard9 (the exit comes one too late)."""
import sys,os,re,itertools,pathlib,subprocess,tempfile,collections,hashlib,gzip
from concurrent.futures import ThreadPoolExecutor
H=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(H.parent/'cycle33-sets')); import rewrite as W, measure as M
SP=('early','both','else','not','value','let')
CHG={'ptr':'fn chgk(k: Keep, v: u8) -> Keep { let Keep { at, mem, life } = k; loan_read(life) { |s| let w = ref_from_ptr(write, at, s); store(w@no, v) }; Keep { at: at, mem: mem, life: life } }\n','heap':'fn chgk(k: Keep, v: u8) -> Keep { let Keep { data, no } = k; Keep { data: data, no: v } }\n'}
COM='fn chg(s: Slot, v: u8) -> Slot { match s { Empty => { Slot::Empty }, Full(k) => { Slot::Full(chgk(k, v)) }, } }\n'
NUM='''
struct Page { no: u8 }
struct Keep { no: u8 }
sum Slot { Empty, Full(Keep), }
fn open(v: u8) -> Slot {
    match try_allocate_one<Page>() { None => { Slot::Empty }, Some(g) => { let OneBacking { allocation: mem, raw: w } = g; deallocate(mem, w); Slot::Full(Keep { no: v }) }, }
}
fn end(k: Keep) -> u8 { k@no }
'''
CHG['num']='fn chgk(k: Keep, v: u8) -> Keep { Keep { no: v } }\n'; HEAD={'ptr':W.PTR,'heap':W.HEAP,'num':NUM}
def make(a,sp,f=None):
    """the text, or None when the spelling cannot be written"""
    kind,ex,by,carry,X,Y,cond=a; S=carry=='sum'; loop=ex!='return'; out='continue' if ex=='continue' else 'break' if ex=='break' else 'return'; two=X=='two'
    fin=lambda e,s:e if s else f'Slot::Full({e})'
    def op(o,x,s,who):      # statements, expression, is it a Slot
        cl='close' if s else 'end'; chg='chg' if s else 'chgk'; v,w=('30','7') if who=='X' else ('31','8')
        if o=='two': return (f'let g{who} = close(b); ','a',True) if who=='X' else (f'let g{who} = close(a); ','b',True)
        if o=='keep': return '',x,s
        if o=='chg': return '',f'{chg}({x}, u8({v}))',s
        return f'let g{who} = {cl}({x}); ','Slot::Empty' if o=='end' else f'open(u8({w}))',True
    x0='l' if loop else 'a'; C={'var':'c','round':'i == usize(1)','true':'true','false':'false','guard':'n >= usize(9)' if f=='guard9' else 'n >= usize(8)'}[cond]; own=by=='own'
    sx,ex_,xs=('','Slot::Empty',True) if own else op(X,x0,S,'X'); sy,ey,ys=op(Y,'z' if own else x0,False if own else S,'Y')
    if f=='leak-exit': sx,ex_,xs='','Slot::Empty',True
    if f=='twice': sx=f'let gX = {"close" if S else "end"}({x0}); '
    if f=='leak-rest': sy,ey,ys='','Slot::Empty',True
    if cond=='guard': sy='let k8 = loan_read(t8) { |q| read(element(array_span(q), n)) }; '+sy
    if by=='alloc': sy='let uO = end(o); '+sy
    if loop and not S and (out=='continue' and xs or ys): return None
    def leave(how,s,e,t):   # an arm that leaves
        if how=='return': return f'{s}return {fin(e,t)};'
        if how=='break': return f'{s}break {fin(e,t)};'
        return f'{s}let m{how[:0]} = {e if t or not S else fin(e,t)}; continue(m, i + usize(1));'
    go=lambda:leave('continue' if loop else 'return',sy,ey,ys)
    def choose(A,B,turn=False):   # A the way out, B the way on
        if by=='if': return f'if (!{{ {C} }}) {{ {B} }} else {{ {A} }}' if turn else f'if ({C}) {{ {A} }} else {{ {B} }}'
        if by=='tag': return f'match if ({C}) {{ Side::Left }} else {{ Side::Right }} {{ '+(f'Right => {{ {B} }}, Left => {{ {A} }}, }}' if turn else f'Left => {{ {A} }}, Right => {{ {B} }}, }}')
        h,o=('open(u8(2))','o') if by=='alloc' else (x0,'z'); return f'match {h} {{ '+(f'Full({o}) => {{ {B} }}, Empty => {{ {A} }}, }}' if turn else f'Empty => {{ {A} }}, Full({o}) => {{ {B} }}, }}')
    A=leave(out,sx,ex_,xs); tail=(sy+(f'let m = {ey if ys or not S else fin(ey,ys)}; continue(m, i + usize(1));' if loop else fin(ey,ys)))
    if sp in('early','not'):
        t=sp=='not'; b=(f'let {"o" if by=="alloc" else "z"} = ' if by in('alloc','own') else '')+choose(A,{'alloc':'o','own':'z'}.get(by,'unit'),t)+'; '+tail
    elif sp=='both': b=choose(A,go())+(';' if loop else '')
    elif sp=='else':
        if loop or own or by=='alloc' or Y=='chg' or cond=='guard' and 0: return None
        b=choose(A,sy+'unit' if sy else 'unit')+'; '+fin(ey,ys)
        if not sy: return None
    else:
        common=S or xs or ys; ve=(lambda e,t:fin(e,t) if common else e); v=choose(f'{sx}{ve(ex_,xs)}',f'{sy}{ve(ey,ys)}')
        if loop and (by in('alloc','own') and out!='continue' or not S and common): return None
        if not loop: b=f'let r = {v}; {"r" if common else "Slot::Full(r)"}' if sp=='let' else v if common else None
        elif out=='continue': b=f'let m = {v}; continue(m, i + usize(1));' if sp=='let' else f'continue({v}, i + usize(1));'
        else:
            if sp=='value': return None
            b=f'let m = {v}; if ({C}) {{ {out} {"m" if common else "Slot::Full(m)"}; }} else {{ unit }}; continue(m, i + usize(1));'
        if b is None: return None
    T='Slot' if S else 'Keep'; t8='let t8 = Array<u8,8> { u8(1), u8(2), u8(3), u8(4), u8(5), u8(6), u8(7), u8(8) }; ' if cond=='guard' else ''
    if loop: b=f'let r = loop (l = a, i = usize(0)) {{ if (i >= n % usize(3)) {{ break {fin("l",S)}; }} else {{ unit }};\n        {b}\n    }}; r'
    fn=f'fn f(a: {T}{", b: Slot" if two else ""}, n: usize, c: bool) -> Slot {{\n    {t8}{b}\n}}\n'
    body=f'usize(close(f(open(u8(5)){", open(u8(6))" if two else ""}, n, c)))' if S else 'match open(u8(5)) { Empty => { usize(0) }, Full(z) => { usize(close(f(z, n, c))) }, }'
    return HEAD[kind]+W.COMMON+CHG[kind]+COM+fn+f'export(c) fn go(c: bool, n: usize) -> usize {{ {body} }}\n'
def truth(a):
    kind,ex,by,carry,X,Y,cond=a
    def run(c,n,f):
        k=[0]
        def opn(v): k[0]+=1; return None if k[0]==f else v
        v=opn(5); b=opn(6) if X=='two' else None
        if carry=='struct' and v is None: return 0,k[0]
        op=lambda o,v,who:b if o=='two' and who=='Y' else v if o in('two','keep') else (None if v is None else 30 if who=='X' else 31) if o=='chg' else None if o=='end' else opn(7 if who=='X' else 8)
        for i in range(n%3 if ex!='return' else 1):
            go=opn(2) is None if by=='alloc' else v is None if by=='own' else {'var':bool(c),'round':i==1,'true':True,'false':False,'guard':n>=8}[cond]
            v=op(X,v,'X') if go and by!='own' else v if go else op(Y,v,'Y')
            if go and ex!='continue': break
        return v or 0,k[0]
    return run
def every():
    for a in itertools.product(('ptr','heap','num'),('return','loop-return','break','continue'),('if','tag','alloc','own'),('sum','struct'),('keep','chg','new','end','two'),('keep','chg','new','two'),('var','round','true','false','guard')):
        kind,ex,by,carry,X,Y,cond=a
        if (X=='two')!=(Y=='two') or X=='two' and (ex!='return' or carry=='struct') or cond=='round' and ex=='return' or by in('alloc','own') and cond!='var': continue
        if by=='own' and (X!='keep' or carry=='struct' or Y=='two') or cond in('true','false') and (X not in('keep','new','two') or Y not in('keep','two')) or cond=='guard' and Y=='new': continue
        for sp in SP:
            if make(a,sp): yield a,sp,None
        if kind=='num': continue
        if cond=='var' and X==Y=='keep' or cond=='guard' and X=='end' and Y=='keep':
            for sp in('early','both'):
                for f in(('guard9',) if cond=='guard' else ('leak-rest',) if by=='own' else ('leak-exit','leak-rest','twice')):
                    if make(a,sp,f): yield a,sp,f
name=lambda a,sp,f:'.'.join(a+(sp,)+((f,) if f else ()))
def one(j):
    c,a,sp,f,go=j
    with tempfile.TemporaryDirectory() as d:
        d=pathlib.Path(d); (d/'a.nl').write_text(make(a,sp,f)); R=[]
        for e in(['--check','a.nl'],['--emit-c-library','l','a.nl']):
            p=subprocess.run([c,*e],cwd=d,capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',p.stderr+p.stdout); R.append('ok' if p.returncode==0 else m[1] if m and p.returncode in(3,4) else f'exit {p.returncode}')
        return name(a,sp,f),a,sp,f,R,M.native(d,truth(a),False) if go and not f and R[1]=='ok' else '-'
def ask(c,k=0): L=list(every()); return [*ThreadPoolExecutor(4).map(one,[(os.path.abspath(c),*x,bool(k) and i%k==0) for i,x in enumerate(L)])]
REAL={'leak-exit':('P5-SCOPE-OBLIGATION','P6-AVAILABILITY-JOIN','P14-BREAK-AVAILABILITY'),'leak-rest':('P5-SCOPE-OBLIGATION','P6-AVAILABILITY-JOIN','P14-BREAK-AVAILABILITY'),'twice':('P3-USE-AFTER-CONSUME',),'guard9':('SPAN-ELEMENT-BOUNDS',)}
if __name__=='__main__':
    C=collections.Counter; A=sys.argv[1:]; L=list(every()); k=0
    if '--run' in A: i=A.index('--run'); k=int(A[i+1]) if i+1<len(A) and A[i+1].isdigit() else 1; A=[x for x in A[:i]]
    print('right',sum(not f for a,_,f in L if a[0]!='num'),'in meanings',len({a for a,_,f in L if not f and a[0]!='num'}),'control',sum(a[0]=='num' for a,_,f in L),'wrong',sum(bool(f) for *_,f in L),'sha256',hashlib.sha256(''.join(name(*x)+'\n'+make(*x) for x in L).encode()).hexdigest())
    if A[0]=='--list': sys.exit()
    N=ask(A[0],k); B=H/'results/5b1a13b0/exits.tsv.gz'
    O={t[0]:t[4] for t in ask(A[1])} if len(A)>1 else {(x:=l.rstrip('\n').split('\t'))[0]:x[1:3] for l in gzip.open(B,'rt')} if B.exists() else {}
    if os.environ.get('SAVE'): gzip.open(os.environ['SAVE'],'wt').write(''.join('\t'.join((t[0],*t[4],t[5][:40]))+'\n' for t in N))
    G=[t for t in N if not t[3]]; ok={t[0]:t[4]==['ok','ok'] for t in G}; con=lambda t:t[1][6] in('true','false')
    K=('ptr','heap','num'); BY=('if','tag','alloc','own'); print('num (no owner at all: the control, it must pass):',C(('constant' if con(t) else 'run time',ok[t[0]],t[4][0]) for t in G if t[1][0]=='num').most_common(6))
    for w,sel in(('condition known only when it runs',lambda t:not con(t)),('constant condition',con)):
        print(f'\n{w}\n| exit | '+' | '.join(f'{k} by {b}' for k in('ptr','heap') for b in('if','tag','alloc','own'))+' |\n'+'| --- '*9+'|')
        for e in('return','loop-return','break','continue'):
            print(f'| {e} | '+' | '.join(f'{sum(ok[t[0]] for t in g)}/{len(g)}' if (g:=[t for t in G if sel(t) and t[1][:3]==(k,e,b)]) else '-' for k in('ptr','heap') for b in('if','tag','alloc','own'))+' |')
        mean=collections.defaultdict(dict)   # what even the control refuses is not counted: it has nothing to do with owners
        for t in G:
            if sel(t) and ok['num.'+t[0].split('.',1)[1]]: mean[t[1]][t[2]]=ok[t[0]]
        for kd in('ptr','heap'):
            m={a:v for a,v in mean.items() if a[0]==kd}; sp=[a for a,v in m.items() if len(set(v.values()))>1]
            print(f'{kd}: meanings {len(m)}, all spellings pass {sum(all(v.values()) for v in m.values())}, none {sum(not any(v.values()) for v in m.values())}, SPLIT {len(sp)} | by spelling:',{s:f'{sum(v.get(s,False) for v in m.values())}/{sum(s in v for v in m.values())}' for s in SP},'| split e.g.',['.'.join(a) for a in sp[:3]])
        for nm,kd,ex in(('return, heap passes',  'heap',('return',)),('loops (heap cannot be carried), control passes','num',('loop-return','break','continue'))):
            h=[t for t in G if sel(t) and t[1][0]=='ptr' and t[1][1] in ex and ok[kd+t[0][3:]]]; print(nm+':',len(h),'of these ptr passes:',sum(ok[t[0]] for t in h))
    bad=[t for t in N if t[3]]; print('\nWRONG ACCEPTED',[t[0] for t in bad if 'ok' in t[4]],'| refused with',C((t[3],t[4][0]) for t in bad).most_common(9)); r=[t for t in bad if t[4][0] in REAL[t[3]]]; print('wrong ones refused for the real reason',dict(C((t[1][0],t[3]) for t in r)),'for another',dict(C((t[1][0],t[4][0]) for t in bad if t not in r))); print('check and C differ',len(q:=[t[0] for t in N if (t[4][0]=='ok')!=(t[4][1]=='ok')]),q[:4])
    print('run',C(t[5][:5] for t in G),[(t[0],t[5][:160]) for t in G if t[5][:5] not in('-','right')][:4]); print('ptr, right, refused with',C(t[4][0] for t in G if t[1][0]=='ptr' and t[4][0]!='ok').most_common(8),'| heap',C(t[4][0] for t in G if t[1][0]=='heap' and t[4][0]!='ok').most_common(6))
    if O: l=[t for t in G if any(x=='ok'!=y for x,y in zip(O[t[0]],t[4]))]; print('LOST',len(l),'(condition known when it runs:',sum(not con(t) for t in l),')',[(t[0],t[4][0]) for t in l[:6]],'| gained',sum(ok[t[0]] and O[t[0]]!=['ok','ok'] for t in G))
