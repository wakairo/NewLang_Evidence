"""table.py NEW [OLD] [--run] [--keep DIR]: every combination of the axes of #2657 issuecomment-8271958403. What did main accept, in `--check` and as C, that NEW refuses? About a minute for one compiler.
Without OLD, the answers of main a674fc06 are read from results/a674fc06/table.tsv.gz. --run builds what NEW accepts with ASan and UBSan and runs it, every allocation failing in turn (about 4 more minutes).
table.py --list: the numbers and the sha256 of all programs together.
  who      one: one owner, one arm passes it, the other ends it; both: one owner, both arms pass it; two: each arm passes another owner and ends the other
  content  keep | chg (written), again (destroyed, initialized in the same empty slot), slot (the slot taken again), dom (a new LifetimeDomain), each in one arm, or both with different values; chg also the same value
  source   struct: a parameter of struct; parts: three parameters; sum: a parameter of sum, opened; open: the result of a call; alloc: allocated there
  carry    sum | struct;  join  if | tag (match on a choice) | mif (an `if` in an arm of a match: of the owner's own sum or allocation, else of a tag);  cond  var | true | false
  build    before the arms | in the arms;  end  here | ret (the function gives it back)
Entries: --check and C as a library with `export(c)`; the same text with a `main` that calls it with constants, --check and C."""
import sys,os,re,gzip,hashlib,itertools,pathlib,subprocess,tempfile,collections
from concurrent.futures import ThreadPoolExecutor
H=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(H)); import rewrite as W, measure as M
CONT={'keep':('keep',0,'keep',0),'chg-one':('chg',30,'keep',0),'chg-diff':('chg',30,'chg',31),'chg-same':('chg',30,'chg',30),**{f'{o}-one':(o,30,'keep',0) for o in('again','slot','dom')},**{f'{o}-both':(o,30,o,31) for o in('again','slot','dom')}}
AX=dict(who=('one','both','two'),content=tuple(CONT),source=('struct','parts','sum','open','alloc'),carry=('sum','struct'),join=('if','tag','mif'),cond=('var','true','false'),build=('before','in'),end=('here','ret'))
TAIL=bool(os.environ.get('TAIL'))   # TAIL=1: a function that gives the owner back has the choice itself as its end, without `let r = ..; r`. Then give OLD too
FAULT=('leak','pass-ended','fact','mix')
def why_not(a):
    who,cont,src,carry,join,cond,build,end=a; opened=src in('sum','open','alloc')
    if who=='one' and (cont.endswith(('-both','-diff','-same'))): return 'only one arm passes the owner: the same as -one'
    if who=='one' and carry=='struct': return 'the arm that ends the owner has no struct to give'
    if carry=='struct' and opened and (join=='mif' or end=='ret'): return 'no struct to give when there is no owner (allocation failed)'
def make(a,fault=None):
    who,cont,src,carry,join,cond,build,end=a; two=who=='two'; I=(1,2) if two else (1,); oA,vA,oB,vB=CONT[cont]; opened=src in('sum','open','alloc'); sumc=carry=='sum'
    wrap=lambda x:f'Slot::Full({x})' if sumc else x; K=lambda i,s='':f'Keep {{ at: at{i}{s}, mem: mem{i}{s}, life: life{i}{s} }}'
    def give(i,o,v,s):   # the arm passes owner i, after o
        if fault=='mix' and two: return wrap(f'Keep {{ at: at{i}, mem: mem{3-i}, life: life{i} }}')
        if o=='keep': return wrap(f'z{i}' if build=='before' else K(i))
        t='' if build=='in' else f'let Keep {{ at: at{i}{s}, mem: mem{i}{s}, life: life{i}{s} }} = z{i}; '; q='' if build=='in' else s; at,mem,life=f'at{i}{q}',f'mem{i}{q}',f'life{i}{q}'
        if o=='chg': return t+f'loan_read({life}) {{ |s| let w = ref_from_ptr(write, {at}, s); store(w@no, u8({v})) }}; '+wrap(f'Keep {{ at: {at}, mem: {mem}, life: {life} }}')
        t+=f'let e{s} = loan_exclusive_read({life}) {{ |x1| destroy({at}, x1) }}; '; slot=f'e{s}'
        if o in('slot','dom'): t+=f'let r{s} = erase_slot<Page>(e{s}); '+(f'finalize_domain({life}); let n{s}l = lifetime_domain(); ' if o=='dom' else '')+f'let p{s} = into_slot<Page>(r{s}); '; slot=f'p{s}'
        if o=='dom': life=f'n{s}l'
        return t+f'let n{s} = loan_read({life}) {{ |s| initialize({slot}, Page {{ no: u8({v}) }}, s) }}; '+wrap(f'Keep {{ at: n{s}, mem: {mem}, life: {life} }}')
    stop=lambda i,s:f'let g{s} = end('+(f'z{i}' if build=='before' else K(i))+'); '
    A=(stop(2,'A') if two and fault!='leak' else '')+give(1,oA,vA,'A'); 
    if fault=='pass-ended': A=stop(1,'X')+A
    B=(stop(1,'B') if two else '')+give(2,oB,vB,'B') if two else (give(1,oB,vB,'B') if who=='both' else ('' if fault=='leak' else stop(1,'B'))+'Slot::Empty')
    two_way=f'if (c) {{ {A} }} else {{ {B} }}'; pre=''
    if join=='tag': pre='let side = if (c) { Side::Left } else { Side::Right }; '; two_way=f'match side {{ Left => {{ {A} }}, Right => {{ {B} }}, }}'
    if join=='mif' and not opened: pre='let side = if (d) { Side::Left } else { Side::Right }; '; two_way=f'match side {{ Left => {{ {two_way} }}, Right => {{ {(stop(2,"D") if two else "")+give(1,"keep",0,"D")} }}, }}'
    fin=(lambda x:f'close({x})') if sumc else (lambda x:f'end({x})'); outer=join=='mif' and opened   # the match of the owner itself gives the result
    zero='Slot::Empty' if outer or end=='ret' else 'u8(0)'; opens=''
    for i in I:
        if src in('struct','sum','open') and build=='in': opens+=f'let Keep {{ at: at{i}, mem: mem{i}, life: life{i} }} = z{i}; '
        if src in('parts','alloc') and build=='before': opens+=f'let z{i} = {K(i)}; '
    fact=fault=='fact'; last=lambda x:(f'let y = {fin(x)}; let t = Array<u8,8> {{ '+', '.join(f'u8({j})' for j in range(8))+' }; loan_read(t) { |q| read(element(array_span(q), usize(y))) }') if fact else fin(x)
    inner=opens+pre+(two_way if outer else two_way if TAIL and end=='ret' else f'let r = {two_way}; '+('r' if end=='ret' else last('r')))
    def owners(how,txt):
        for i in reversed(I):
            lost='' if i==1 else 'let g0 = end('+('z1' if src!='alloc' or build=='before' and 0 else 'z1' if src!='alloc' else K(1))+'); '
            if how=='alloc': txt=f'match try_allocate_one<Page>() {{ None => {{ {lost}{zero} }}, Some(g{i}) => {{\n        let OneBacking {{ allocation: mem{i}, raw: w{i} }} = g{i}; let q{i} = into_slot<Page>(w{i}); let life{i} = lifetime_domain(); let at{i} = loan_read(life{i}) {{ |s| initialize(q{i}, Page {{ no: u8({4+i}) }}, s) }};\n        {txt} }}, }}'
            else: txt=f'match {"k%d"%i if how=="sum" else "open(u8(%d))"%(4+i)} {{ Empty => {{ {"let g0 = close(k2); " if how=="sum" and two and i==1 else lost}{zero} }}, Full(z{i}) => {{\n        {txt} }}, }}'
        return txt
    core=owners(src,inner) if opened else inner
    if outer and not(TAIL and end=='ret'): core=f'let r = {core}; '+('r' if end=='ret' else last('r'))
    R=('Slot' if sumc else 'Keep') if end=='ret' else 'u8'; cv={'var':'c','true':'true','false':'false'}[cond]; dv='probe(n)' if cond=='var' else 'true'; fn=''; done=(lambda x:f'usize({fin(x)})') if end=='ret' and not fact else (lambda x:f'usize({x})')
    if src in('struct','parts','sum'):
        ps={'struct':lambda i:f'z{i}: Keep','parts':lambda i:f'at{i}: ptr<Page>, mem{i}: Allocation, life{i}: LifetimeDomain','sum':lambda i:f'k{i}: Slot'}[src]
        fn=f'fn step({", ".join(map(ps,I))}, c: bool, d: bool) -> {R} {{\n    {core}\n}}\n'
        if src=='sum': body=done(f'step({", ".join(f"open(u8({4+i}))" for i in I)}, {cv}, {dv})')
        else:
            arg=', '.join(f'y{i}' if src=='struct' else f'p{i}, m{i}, l{i}' for i in I); body=(''.join(f'let Keep {{ at: p{i}, mem: m{i}, life: l{i} }} = y{i}; ' for i in I) if src=='parts' else '')+done(f'step({arg}, {cv}, {dv})')
            for i in reversed(I): body=f'match open(u8({4+i})) {{ Empty => {{ {"let g0 = end(y1); " if i==2 else ""}usize(0) }}, Full(y{i}) => {{ {body} }}, }}'
    elif end=='ret': fn=f'fn step(c: bool, d: bool) -> {R} {{\n    {core}\n}}\n'; body=done(f'step({cv}, {dv})')
    else: fn=f'fn step(c: bool, d: bool) -> u8 {{\n    {core}\n}}\n' if cond=='var' and 0 else ''; body=(f'let c = {cv}; ' if cond!='var' else '')+f'let v = {{ {core} }}; usize(v)'
    cp='c' if cond=='var' or src in('struct','parts','sum') or end=='ret' else 'c9'
    if fact and end=='ret': body=None
    text=None if body is None else W.PTR+W.COMMON+fn+f'export(c) fn go({cp}: bool, n: usize) -> usize {{\n    {body}\n}}\n'
    def run(c,n,f):
        c={'var':c,'true':1,'false':0}[cond]; d=n%2==0 if cond=='var' else True
        al=2 if src=='sum' and two else 1 if not two or f==1 else 2
        if 0<f<=al: return 0,al
        if join=='mif' and not opened and not d: return 5,al
        if c: return (5 if oA=='keep' else vA),al
        if who=='one': return 0,al
        return ((6 if two else 5) if oB=='keep' else vB),al
    return text,run
MAIN='fn main() -> unit { let r1 = go(true, usize(0)); let r2 = go(false, usize(0)); assert(r1 < usize(1000)); assert(r2 < usize(1000)) }\n'
def every():
    for a in itertools.product(*AX.values()):
        if not why_not(a): yield a,None
    for n,a in enumerate(itertools.product(*AX.values())):
        if why_not(a) or a[5]!='var': continue
        for f in FAULT:
            if f=='leak' and a[0]=='both' or f=='mix' and not(a[0]=='two' and a[6]=='in' and a[1]=='keep') or f=='fact' and (a[7]=='ret' or a[1]=='keep' or a[0]=='one' and 0): continue
            if f in('leak','pass-ended') and a[1]!='keep' and n%4: continue
            yield a,f
name=lambda a,f:'.'.join(a+((f,) if f else ()))
def line(a): return 'deferred' if a[0]=='two' and not(a[1]=='keep' and a[6]=='before') else 'line'
def one(j):
    c,a,f,run=j; t,model=make(a,f)
    with tempfile.TemporaryDirectory() as d:
        d=pathlib.Path(d); (d/'a.nl').write_text(t); (d/'m.nl').write_text(t.replace('export(c) fn','fn')+MAIN); R=[]
        for e in(['--check','a.nl'],['--emit-c-library','l','a.nl'],['--check','m.nl'],['--emit-c17-to','p.c','m.nl']):
            p=subprocess.run([c,*e],cwd=d,capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',p.stderr+p.stdout); R.append('ok' if p.returncode==0 else m[1] if m and p.returncode in(3,4) else f'exit {p.returncode}')
        r='-'
        if run and not f and R[1]=='ok': r=M.native(d,model,False)
        if run and not f and R[3]=='ok' and r in('-','right'):
            g=subprocess.run(['gcc','-std=c17','-O1','-g0','-fsanitize=address,undefined','-fno-sanitize-recover=all','p.c','-o','p'],cwd=d,capture_output=True,text=True); r='BUILD' if g.returncode else 'right' if subprocess.run(['./p'],cwd=d,capture_output=True).returncode==0 else 'WRONG'
    return name(a,f),a,f,R,r
def ask(c,run=False):
    with ThreadPoolExecutor(4) as x: return {r[0]:r for r in x.map(one,[(os.path.abspath(c),a,f,run) for a,f in every()])}
if __name__=='__main__':
    a=sys.argv[1:]; run='--run' in a; a=[x for x in a if x!='--run']; keep=None
    if '--keep' in a: i=a.index('--keep'); keep=pathlib.Path(a[i+1]); del a[i:i+2]; keep.mkdir(parents=True,exist_ok=True); [(keep/(name(x,f)+'.nl')).write_text(make(x,f)[0]) for x,f in every()]
    L=list(every()); C=collections.Counter; tot=1
    for v in AX.values(): tot*=len(v)
    print('combinations',tot,'| cannot be written',sum(bool(why_not(x)) for x in itertools.product(*AX.values())),dict(C(w for x in itertools.product(*AX.values()) if (w:=why_not(x)))),'\nright programs',sum(not f for _,f in L),dict(C((x[0],line(x)) for x,f in L if not f)),'| wrong programs',sum(bool(f) for _,f in L),dict(C(f for _,f in L if f)),'\nsha256',hashlib.sha256(''.join(name(x,f)+'\n'+make(x,f)[0] for x,f in L).encode()).hexdigest())
    if a[0]=='--list': sys.exit()
    N=ask(a[0],run); B=H/'results/a674fc06/table.tsv.gz'
    if a[0]=='--save' : pass
    if len(a)>1: O={k:r[3] for k,r in ask(a[1]).items()}
    elif B.exists(): O={(x:=l.rstrip('\n').split('\t'))[0]:x[1:5] for l in gzip.open(B,'rt')}
    else: O={k:r[3] for k,r in N.items()}
    if os.environ.get('SAVE'): gzip.open(os.environ['SAVE'],'wt').write(''.join('\t'.join((k,*r[3],r[4]))+'\n' for k,r in N.items()))
    G=[r for r in N.values() if not r[2]]; bad=[r for r in N.values() if r[2]]; E=('--check, library','C, library','--check, main','C, main')
    print('\n| right programs | '+' | '.join(E)+' |\n'+'| --- '*5+'|')
    for l in('line','deferred'):
        S=[r for r in G if line(r[1])==l]; print(f'| {l}: {len(S)}, main accepts | '+' | '.join(str(sum(O[r[0]][i]=='ok' for r in S)) for i in range(4))+' |\n| NEW accepts | '+' | '.join(str(sum(r[3][i]=='ok' for r in S)) for i in range(4))+' |\n| **LOST** | '+' | '.join(f'**{sum(O[r[0]][i]=="ok"!=r[3][i] for r in S)}**' for i in range(4))+' |')
    print('\n--check ok but no C: NEW',sum((r[3][0]=='ok')!=(r[3][1]=='ok') or (r[3][2]=='ok')!=(r[3][3]=='ok') for r in G),'main',sum((O[r[0]][0]=='ok')!=(O[r[0]][1]=='ok') or (O[r[0]][2]=='ok')!=(O[r[0]][3]=='ok') for r in G)); print('WRONG ONES ACCEPTED:',len(q:=[r[0] for r in bad if 'ok' in r[3]]),q[:6],'| refused with',C(r[3][0] for r in bad).most_common(7))
    print('says Deferred for one owner:',len(q:=[r[0] for r in G if r[1][0]!='two' and any('DEFERRED' in x for x in r[3])]),q[:3]); print('run:',C(r[4][:5] for r in G),[(r[0],r[4][:200]) for r in G if r[4][:5] in('WRONG','BUILD','TIMEO')][:4])
    LO=[r for r in G if line(r[1])=='line' and any(O[r[0]][i]=='ok'!=r[3][i] for i in range(4))]
    for i,n in enumerate(AX): print(f'  lost, by {n}:',dict(C(r[1][i] for r in LO)),'| refused by NEW in all entries:',dict(C(r[1][i] for r in G if line(r[1])=='line' and 'ok' not in r[3]))); 
    print('lost:',*[f'{r[0]}  {[x for x in r[3] if x!="ok"][0]}' for r in LO[:12]],sep='\n  ')
