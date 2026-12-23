import re,collections,os
oom=lambda n:bool(re.search('rollback|oom|named|fault',n))
F=re.compile(r'\d+ - (\S+) \((Failed|Timeout|SEGFAULT|Subprocess aborted|Child aborted|Not Run|ILLEGAL|OTHER_FAULT)\)')
H=collections.defaultdict(lambda:collections.defaultdict(set)); other=collections.Counter(); br={}
for l in open('r2'):
    a=l.rstrip().split('\t'); br[a[4]]=a[3]
for l in open('fjobs.tsv'):
    run,jid,name,sha,att=l.rstrip('\n').split('\t')
    t=open('fl/'+jid).read(); fs=F.findall(t)
    k='ASan' if name.startswith('ASan') else 'UBSan' if name.startswith('UBSan') else name[:12].replace(' ','_')
    if fs:
        for n,w in fs: H[sha][n].add((k,w))
    else: other[(k,(re.findall(r'##\[error\](.*)',t) or ['?'])[0][:70])]+=1; H[sha]
print('heads',len(H),'branches',len({br.get(s) for s in H}))
cl=collections.Counter()
for s,d in H.items():
    if not d: cl['no ctest failure']+=1; continue
    gcc=any('GCC' in {k for k,_ in v} for v in d.values())
    fn=any('GCC' in {k for k,_ in v} and not oom(n) for n,v in d.items())
    allt=all(w=='Timeout' for v in d.values() for _,w in v)
    cl['GCC non-oom catches' if fn else 'GCC oom only' if gcc else 'timeouts only (not GCC)' if allt else 'other config only']+=1
    if not fn: print(s[:8],br.get(s,'')[:28],{n:sorted(v) for n,v in list(d.items())[:4]},len(d))
print(cl); print(other.most_common(25))
print('=====')
import json
J=json.load(open('times.json'))
eff={'GCC':4613/1611,'Clang':3837/1327,'GCC_Release':3725/1359,'Production_C':6619/2225,'ASan':14252/6357,'UBSan':6833/2915}
real=[(s,d) for s,d in H.items() if d and not all(w=='Timeout' for v in d.values() for _,w in v)]
print('real',len(real))
for lim in (0,.5,1,2,3,5,1e9):
    keep={n for n,v in J['GCC'].items() if not oom(n) or v<=lim}
    al=set().union(*J.values()); 
    use=lambda n:(not oom(n)) or (J['GCC'].get(n,0)<=lim)
    T={k:sum(v for n,v in d.items() if use(n))/eff[k]/60 for k,d in J.items()}
    miss=[s[:8] for s,d in real if not any(use(n) for n in d)]
    mg=[s[:8] for s,d in real if not any(use(n) and any(k in('GCC',) for k,_ in v) for n,v in d.items())]
    print(lim,'tests',sum(map(use,J['GCC'])),{k:round(x,1) for k,x in T.items()},'missed all-config',miss,'missed GCC only',mg)
