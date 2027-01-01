"""first_use.py COMPILER MTYPES.py OUT: #2662, PR 2671. (1) Every type of the table in seven wrappings, first used in one of seven places (straight, in the arm of an allocation, in a loop, in an `if`, nested, after a loop,
in a function that only an arm calls): the answer must not depend on the place, and what becomes C is built and run with the test of the value of types_run.py. (2) The same with one fault for what must be ended: not ended,
ended twice, the whole left. (3) A ptr carried in a sum: read while its target lives (right), after it ended, through another domain, or after a store through another way (the value must be the new one)."""
import sys,re,subprocess,pathlib,collections,itertools
from concurrent.futures import ThreadPoolExecutor
H=pathlib.Path(__file__).resolve().parent; C,MT,O=sys.argv[1],sys.argv[2],pathlib.Path(sys.argv[3]); O.mkdir(parents=True,exist_ok=True); s=(H/'types_run.py').read_text(); exec(s[s.index('import sys'):s.index('def one(j)')]); own={k for k in T if k in('HeapArray','struct with HeapArray','LifetimeDomain','struct with LifetimeDomain','grant struct','Owner')}
WR={**{k:(v[0],v[1],v[2]) for k,v in W.items()},'Result':('Result<{t},u8>','','Result<{t},u8>::Ok({v})'),'sum of Option':('U','sum U {{ Nil, Full(Option<{t}>), }}\n','U::Full(Option<{t}>::Some({v}))'),'struct in sum':('U','struct W {{ f: {t}, g: u8 }}\nsum U {{ Nil, Full(W), }}\n','U::Full(W {{ f: {v}, g: u8(9) }})')}
def fin(w,use,x):
    if w=='Result': return f'match {x} {{ Err(e0) => {{ unit }}, Ok(q) => {{ {use.replace("X","q")} unit }}, }};'
    if w=='sum of Option': return f'match {x} {{ Nil => {{ unit }}, Full(q0) => {{ match q0 {{ None => {{ unit }}, Some(q) => {{ {use.replace("X","q")} unit }}, }} }}, }};'
    if w=='struct in sum': return f'match {x} {{ Nil => {{ unit }}, Full(q0) => {{ let W {{ f, g }} = q0; {use.replace("X","f")} unit }}, }};'
    return G['finish'](w,use,x)
AL='match try_heap_array<u8>(usize(1)) {{ None => {{ unit }}, Some({0}) => {{ release_heap({0}); {1} }}, }}'; TT='let t = match try_heap_array<u8>(usize(1)) { None => { false }, Some(h9) => { release_heap(h9); true }, }; '
PL={'straight':lambda b:b,'alloc':lambda b:AL.format('h1',b),'loop':lambda b:f'loop (i = usize(0)) {{ if (i >= usize(2)) {{ break unit; }} else {{ unit }}; {b}; continue(i + usize(1)); }}','if':lambda b:TT+f'if (t) {{ {b} }} else {{ unit }}','nested':lambda b:TT+AL.format('h1',f'if (t) {{ loop (i = usize(0)) {{ if (i >= usize(2)) {{ break unit; }} else {{ unit }}; {AL.format("h2",b)}; continue(i + usize(1)); }} }} else {{ unit }}'),
 'after-loop':lambda b:'let n0 = loop (i = usize(0)) { if (i >= usize(2)) { break i; } else { unit }; continue(i + usize(1)); }; assert(n0 == usize(2)); '+b,'callee':None}
def prog(c,w,pl,f=None):
    t,decl,make,use=T[c]; wt,wd,wv=WR[w]; val=wv.format(t=t,v='v0'); e=fin(w,use,'v1')
    if f=='not-ended': e=fin(w,'','v1') if w!='plain' else ''
    if f=='whole-left': e=''
    if f=='twice':
        z=use
        for m in re.finditer(r'let \w+ [{] ([^}]*) [}]|let (\w+) =',use):
            for n in (m[1].split(', ') if m[1] else [m[2]]): z=re.sub(rf'(?<![\w:] )\b{n}\b(?!:)',n+'8',z) if not m[1] else re.sub(rf'\b{n}\b',n+'8',z)
            if m[1]: z=z.replace(', '.join(n+'8' for n in m[1].split(', ')),', '.join(f'{n}: {n}8' for n in m[1].split(', ')),1)
        e=e+' '+fin(w,z,'v1').replace('let W { f, g }','let W { f: f8, g: g8 }').replace('X','f').replace('q','q8') if False else e+' '+fin(w,z,'v1').replace('let W { f, g }','let W { f: f8, g: g8 }').replace('= f;','= f8;').replace('(f)','(f8)')
    b=make(f'let v1 = {val}; {e}')+' unit'; d=decl+wd.format(t=t)
    return d+(f'fn sub() -> unit {{ {b} }}\nfn work() -> unit {{ {PL["alloc"]("sub()")} }}\n' if pl=='callee' else f'fn work() -> unit {{\n    {PL[pl](b)}\n}}\n')+'fn main() -> unit { work() }\n'
def ptrs(w,how,when):
    """a ptr to a number in allocated storage, in a sum; X is read through the ptr that comes back"""
    wt,wd,wv=WR[w]; t='ptr<u16>'; wt=wt.format(t=t); val=wv.format(t=t,v='at'); fn=''
    read=f'let y = loan_read({"other" if when=="other" else "life"}) {{ |s| read(ref_from_ptr(read, X, s)) }}; assert(y == u16({8 if when=="stored" else 7}));'
    free='let sl = loan_exclusive_read(life) { |z| destroy(at, z) }; let raw2 = erase_slot<u16>(sl); '; end='finalize_domain(life); '; rest='deallocate(alloc, raw2); '
    get={'inline':f'let v1 = {val};','ret':f'let v1 = give(at);','arg':f'let v1 = {val};','pass':f'let v3 = {val}; let v1 = same(v3);','loop':f'let v1 = loop (i = usize(0), x = {val}) {{ if (i >= usize(2)) {{ break x; }} else {{ unit }}; continue(i + usize(1), x); }};','if':f'{TT}let v1 = if (t) {{ {val} }} else {{ {val} }};'}[how]
    if how=='ret': fn=f'fn give(at: {t}) -> {wt} {{ {val} }}\n'
    if how=='pass': fn=f'fn same(a: {wt}) -> {wt} {{ a }}\n'
    u=fin(w,read,'v1')
    if how=='arg':
        fn=f'fn eat(a: {wt}, life: ref<read,LifetimeDomain>) -> unit {{ {fin(w,re.sub(r"loan_read[(](life|other)[)] { [|]s[|] (.*?) };",r"\2;",read).replace(", s)",", life)"),"a")} unit }}\n'; u=f'loan_read({"other" if when=="other" else "life"}) {{ |s| eat(v1, s) }};'
    st='loan_read(life) { |s| store(ref_from_ptr(write, at, s), u16(8)) };' if when=='stored' else ''
    b=f'let OneBacking {{ allocation: alloc, raw: rw }} = g; let se = into_slot<u16>(rw); let life = lifetime_domain(); let other = lifetime_domain(); let at = loan_read(life) {{ |s| initialize(se, u16(7), s) }}; {get} {st} '+(free+u+end if when=='after' else u+free+end)+rest+'finalize_domain(other); unit'
    return wd.format(t=t)+fn+f'fn main() -> unit {{ match try_allocate_one<u16>() {{ None => {{ unit }}, Some(g) => {{\n    {b} }}, }} }}\n'
def go(j):
    n,s=j; f=O/(n.replace(' ','_')+'.nl'); f.write_text(s); q=lambda *a:subprocess.run([C,*a,str(f)],capture_output=True,text=True); code=lambda p:'ok' if p.returncode==0 else (re.search(r'\[([A-Z0-9-]+)\]',p.stderr+p.stdout) or [0,f'exit {p.returncode}'])[1]
    a=code(q('--check')); b=code(q('--emit-c17-to',str(f)+'.c')); r='-'
    if b=='ok': g=subprocess.run(['gcc','-std=c17','-O1','-g0','-fsanitize=address,undefined','-fno-sanitize-recover=all',str(f)+'.c','-o',str(f)+'.x'],capture_output=True,text=True); r='BUILD' if g.returncode else 'right' if subprocess.run([str(f)+'.x'],capture_output=True).returncode==0 else 'WRONG'; pathlib.Path(str(f)+'.x').unlink(missing_ok=True)
    return n,(a,b,r)
K=collections.Counter; J={}
for c,w,p in itertools.product(T,WR,PL): J['use',c,w,p]=prog(c,w,p)
for c,w,p,f in itertools.product(own,WR,('straight','alloc','if'),('not-ended','twice','whole-left')): J['bad',c,w,p,f]=prog(c,w,p,f)
for w,h,x in itertools.product(('sum','Option','Result','sum of Option'),('inline','ret','arg','pass','loop','if'),('before','stored','after','other')): J['ptr',w,h,x]=ptrs(w,h,x)
with ThreadPoolExecutor(4) as x: R=dict(zip(J,(v for _,v in x.map(go,[('-'.join(k),s) for k,s in J.items()]))))
U=[k for k in R if k[0]=='use']; off=[]
for c,w in itertools.product(T,WR):
    a={p:R['use',c,w,p] for p in PL}
    if len(set(a.values()))>1: off.append((c,w,dict(a)))
print('first use:',len(U),'programs; answers:',K(R[k][:2] if 'ok' in R[k][:2] else 'refused' for k in U),'run:',K(R[k][2] for k in U)); print('the place changes the answer:',len(off),'of',len(T)*len(WR)); [print('  ',c,'|',w,'|',{p:v for p,v in a.items() if v!=collections.Counter(a.values()).most_common(1)[0][0]},'others',collections.Counter(a.values()).most_common(1)[0][0]) for c,w,a in off[:12]]
B=[k for k in R if k[0]=='bad']; ok=[k for k in B if R['use',k[1],k[2],k[3]][1]=='ok']; print('faults of what must be ended:',len(B),', where the right one passes:',len(ok),', accepted:',[k[1:] for k in B if 'ok' in R[k][:2]][:6]); [print('  ',f,K(R[k][0] for k in ok if k[4]==f)) for f in('not-ended','twice','whole-left')]
for x in('before','stored','after','other'): Q=[k for k in R if k[0]=='ptr' and k[3]==x]; print('ptr in a sum,',{'before':'target alive','stored':'target alive, stored to after the ptr was wrapped','after':'target ENDED','other':'ANOTHER domain'}[x],len(Q),K(R[k] for k in Q).most_common(6)); [print('    ',k[1:],R[k]) for k in Q if x in('before','stored') and R[k][2]!='right'][:0]
print('ptr, right ones refused:',[(k[1:],R[k][0]) for k in R if k[0]=='ptr' and k[3] in('before','stored') and R[k][2]!='right'][:12])
