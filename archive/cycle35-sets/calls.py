"""calls.py NEWLANGC NEVER DIR... [--every K] [--right] [--save FILE.tsv]: every call that the sources write, sorted into what decides it (#2596, 2027-01-02).
NEWLANGC is the candidate; NEVER is the same source with Track P's only-summaries.patch and -DNEWLANG_SUMMARY_RETURN=never -DNEWLANG_SUMMARY_ENTRIES=always: it cannot open a body, so it tells whether the audit's word holds.
A call is a place in the source (line:column), found here by reading the source, not taken from the audit. Classes:
  summary   every line of --audit-summaries about the place says that no body was opened, and the comparison with the body was made
  c         the callee is a function of C: there is no body, the declaration is all (row 20)
  named     a body was opened, and the reason says what the summary lacks (NAMED: reason -> row of Track M's table, SUMMARY_TABLE.md)
  gap       the program is known to be right (--right) and refused: an unmet point of the specification; by first diagnosis
  numbers   a body was opened because a relation of numbers or lengths that the caller needs is not in the summary (rows 10-12); the audit tells the diagnosis, not the relation
  needless  a body was opened after a diagnosis, and NEVER, which cannot open one, takes the program: the summaries do
  symptom   a body was opened, only another diagnosis is told, and NEVER does not name what was missing either. To be counted with UNKNOWN
            (the audit gives one diagnosis to every call of a caller that is checked again with bodies; NEVER stops at the first callee without a summary, and that reason is used)
  UNKNOWN   none of these: no line at all | --check takes the program and the audit refuses it | a reason that NAMED does not know | a reason that only points to another definition, when no definition of the unit has a reason of its own | not compared (a limit)
  When the audit stops at a diagnosis but --check and NEVER both take the program, its calls are `summary`: NEVER has no way to open a body. When the audit says WRONG only of summaries marked unused, the lines are read as usual and the program is counted.
  and, by program: NEVER disagrees with the audit (the audit says summaries alone, NEVER refuses; or the other way round and accepts what NEWLANGC refuses)
Shares say nothing about ordinary programs; what counts is that UNKNOWN is 0."""
import sys,os,re,json,pathlib,subprocess,collections
from concurrent.futures import ThreadPoolExecutor
NAMED={'a loop of the unit has a route of its own':'25','takes another owner or link':'1b','returns another owner or link':'1b, 17','takes a ptr':'3, 5, 6','takes a LifetimeDomain':'2','lends a link':'4, 5, 6','ALLOCATED-CAPTURED-JOIN-PRECISION':'16','two arguments can name the same storage':'13','an effect meets what the caller still uses':'13, 15','an effect has no name':'19','in a cycle of calls':'21','never returns':'22','its own check is refused':'23','more questions than one search may ask':'10-12, a limit'}
C='a function of C'; POINTS={'a definition of the unit needs every body'}
def sites(t):
    """calls of functions of the source: {line:column: (caller, callee)}"""
    t=re.sub(r'//[^\n]*',lambda m:' '*len(m[0]),t); t=re.sub(r'"(?:[^"\\\n]|\\.)*"',lambda m:'"'+' '*(len(m[0])-2)+'"',t); D={}
    decl=[(m.start(1),m[1]) for m in re.finditer(r'\bfn\s+([A-Za-z_]\w*)',t)]; names={n for _,n in decl}; at={p for p,_ in decl}; line=[0]+[m.end() for m in re.finditer('\n',t)]
    import bisect
    for m in re.finditer(r'(?<![\w.@])([A-Za-z_]\w*)\s*\(',t):
        if m[1] in names and m.start(1) not in at and not re.match(r'(?:export|extern)\s*\(c\)\s*fn\b',t[m.start(1):m.start(1)+40]):
            i=bisect.bisect_right(decl,(m.start(1),'')); l=bisect.bisect_right(line,m.start(1)); D[f'{l}:{m.start(1)-line[l-1]+1}']=(decl[i-1][1] if i else '',m[1])
    return D
lack={}; NUMBERS=re.compile('(SPAN|USIZE|INTEGER|CHECKED|NUMERIC)-|PROOF-SEARCH')
def run(c,a,f):
    try: p=subprocess.run([c,*a,str(f)],capture_output=True,text=True,timeout=90)
    except subprocess.TimeoutExpired: return 'time','',None
    lack.pop((c,str(f)),0); n=re.search(r'\[SUMMARY-NONE\]: (.*)',p.stderr)
    if n: lack[c,str(f)]=n[1].strip()
    m=re.search(r'error(?:\(\w+\))?\[([A-Z0-9-]+)\]',p.stderr); return p.returncode,p.stdout,m and m[1]
def one(f):
    S=sites(pathlib.Path(f).read_text(errors='replace')); r,o,dr=run(NEW,['--audit-summaries'],f); k,_,d=run(NEW,['--check'],f); q,_,e=run(NEVER,['--check'],f); L=[json.loads(x) for x in o.split('\n') if x.startswith('{')]
    at=collections.defaultdict(list); W=[]
    for l in L:
        if 'call' in l and l.get('place'): at[l['place']].append(l)
    own={l['opened'] for l in L if 'definition' in l and l['opened']}|{l['opened'] for l in L if 'call' in l and l['opened'] and l['from']}|{l['unused'] for l in L if 'function' in l and l.get('unused')}; own-=POINTS
    unused={l['function'] for l in L if 'function' in l and l.get('unused')}; bad=[l['call'] for l in L if 'call' in l and 'SUMMARY-WRONG' in l]; note=''
    if r==5 and bad and all(x in unused for x in bad): r=0; note='WRONG said of a summary that is never used'   # acceptance does not rest on it
    elif k==0 and r==3 and q==0: note='the audit stops at a diagnosis; NEVER takes the program'   # no body can be opened there, so summaries decide
    for p,(a,b) in S.items():
        g=at.get(p,[]); O=sorted({l['opened'] for l in g if l['opened']})
        if k=='time' or k not in(0,3): W.append((p,b,'UNKNOWN',f'--check ends with {k}'))
        elif k==3: W.append((p,b,'gap' if RIGHT else 'refused',d or '-'))
        elif note[:3]=='the': W.append((p,b,'summary',note))
        elif r: W.append((p,b,'UNKNOWN',f'--check takes the program, the audit ends with {r} {dr}'))
        elif not g and q==0 and any('call' in l and l.get('passed') is False for l in L): W.append((p,b,'summary','the audit stops at a body that it cannot prove; NEVER takes the program'))
        elif not g: W.append((p,b,'UNKNOWN','no line'))
        elif not O: n={l['not_compared'] for l in g}-{None}; W.append((p,b,'UNKNOWN','not compared: '+', '.join(sorted(n))) if n and len(n)==len({str(l['not_compared']) for l in g}) else (p,b,'summary',''))
        elif O==[C]: W.append((p,b,'c',''))
        else:
            n=[x for x in O if x in NAMED]; u=[x for x in O if x!=C and x not in NAMED and x not in POINTS]; 
            if n: W.append((p,b,'named',n[0]))
            elif u: W.append((p,b,'symptom' if all(re.fullmatch('[A-Z0-9-]+',x) for x in u) else 'UNKNOWN',u[0]))
            else: z=sorted(own&set(NAMED)); y=sorted(x for x in own-set(NAMED) if re.fullmatch('[A-Z0-9-]+',x)); W.append((p,b,'named',z[0]) if z else (p,b,'symptom',y[0]) if y else (p,b,'UNKNOWN','points to another definition; none has a reason'))
    for i,w in enumerate(W):   # the audit gave only a diagnosis: ask NEVER what it was short of
        if w[2]=='symptom' and q==0: W[i]=(*w[:2],'needless',w[3])
        elif w[2]=='symptom': t=lack.get((NEVER,str(f))); W[i]=(*w[:2],'named',t) if t in NAMED else (*w[:2],'numbers',w[3]) if NUMBERS.match(w[3]) else w
    extra=[p for p in at if p not in S]; alone=k==r==0 and all(w[2] in('summary','c') for w in W)
    nc='' if S else ' (the source has no call)'
    dis='NEVER takes what the candidate refuses' if k==3 and q==0 else f'NEVER: {q} {e}{nc}' if alone and q!=0 else ''
    return str(f),k,W,extra,dis,note
if __name__=='__main__':
    A=sys.argv[1:]; opt=lambda k:(A.pop(i+1),A.pop(i))[0] if k in A and (i:=A.index(k))>=0 else None
    every=int(opt('--every') or 1); save=opt('--save'); RIGHT='--right' in A; A=[a for a in A if a!='--right']; NEW,NEVER=map(os.path.abspath,A[:2]); N=collections.Counter; out=[]
    for d in A[2:]:
        F=[pathlib.Path(x) for x in open(d).read().split('\n') if x] if os.path.isfile(d) else sorted(pathlib.Path(d).rglob('*.nl')); R=[*ThreadPoolExecutor(4).map(one,F[::every])]
        T=N(w[2] for _,_,W,_,_,_ in R for w in W); print(f'\n{d}: programs {len(R)}, accepted {sum(r==0 for _,r,*_ in R)}; calls in the source {sum(T.values())}:',dict(T))
        for k in('named','numbers','needless','symptom','gap','UNKNOWN'):
            c=N(w[3] for _,_,W,_,_,_ in R for w in W if w[2]==k); ex={}
            for f,_,W,*_ in R:
                for w in W:
                    if w[2]==k: ex.setdefault(w[3],f'{f}:{w[0]}')
            for x,n in c.most_common(): print(f'  {k} {n} {x}'+(f' (row {NAMED[x]})' if k=='named' else '')+f'  e.g. {os.path.relpath(ex[x],d) if os.path.isdir(d) else ex[x]}')
        print('  places the audit names and the source reader does not:',sum(len(x) for *_,x,_,_ in R),[(f,x[:2]) for f,_,_,x,_,_ in R if x][:2])
        c=N(x for *_,x,_ in R if x); print('  about the audit itself, programs:',dict(N(x for *_,x in R if x))); print('  NEVER against the audit:',dict(c),[f for f,*_,x,_ in R if x][:3]); out+=[(f,r,*w) for f,r,W,*_ in R for w in W]
    if save: open(save,'w').write(''.join('\t'.join(map(str,x))+'\n' for x in out))
