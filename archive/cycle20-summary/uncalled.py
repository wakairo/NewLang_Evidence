"""uncalled.py NEW BASE C OUT.tsv [--never COMPILER] [--groups a,b] [--part K/N] [--jobs N]: the fixed set, but no function is an entry any more (#2596, stage C).
main and every export(c) function become ordinary functions that nobody calls, and a new empty main is added. So the bodies of the callees are not
opened from an entry, and each definition stands on the summaries of its callees or on the return to today's check. Only here can a wrong
summary change a verdict. Prints lost, new and changed codes; --never (built with NEWLANG_SUMMARY_RETURN=never) counts what the summaries alone accept."""
import sys,re,subprocess,tempfile,pathlib,collections
from concurrent.futures import ThreadPoolExecutor
A=sys.argv[1:]; O={}
for k in('--never','--groups','--part','--jobs'):
    if k in A: i=A.index(k); O[k]=A[i+1]; del A[i:i+2]
C=pathlib.Path(A[2]); L=[l.split('\t')[:2] for l in open(C/'LIST.tsv').read().splitlines()]
if '--groups' in O: L=[l for l in L if l[0] in O['--groups'].split(',')]
if '--part' in O: k,n=map(int,O['--part'].split('/')); L=L[k-1::n]
def change(t):
    t=re.sub(r'\bexport\s*\(\s*c\s*\)\s*(?=fn\b)','',t); t=re.sub(r'\bnonnull\s+','',t); t=re.sub(r'\bfn\s+main\s*\(','fn main_before(',t); return t+'\nfn main() -> unit { unit }\n'
def go(l):
    r=[]
    with tempfile.NamedTemporaryFile('w',suffix='.nl') as f:
        f.write(change((C/l[0]/(l[1]+'.nl')).read_text())); f.flush()
        for c in(A[0],A[1],*([O['--never']] if '--never' in O else [])):
            q=subprocess.run([c,'--check',f.name],capture_output=True,text=True); m=re.search(r':(\d+):[\d:-]+: error\(\w+\)\[([A-Z0-9-]+)\]',q.stderr); r.append('ok' if not q.returncode else f'{m[2]}:{m[1]}' if m and q.returncode==3 else f'CRASH{q.returncode}')
    return r
with ThreadPoolExecutor(int(O.get('--jobs',4))) as x: R=list(x.map(go,L))
open(A[3],'w').write(''.join('\t'.join(l+r)+'\n' for l,r in zip(L,R)))
G=collections.OrderedDict()
for l,r in zip(L,R): G.setdefault(l[0],[]).append((l,r)); G.setdefault('all',[]); G['all'].append((l,r))
print('| group | programs | base accepts | lost | new | another diagnostic | by summaries alone |')
for g in[*[g for g in G if g!='all'],'all']:
    X=G[g]; b=sum(r[1]=='ok' for _,r in X); print(f"| {g} | {len(X)} | {b} | {sum(r[1]=='ok'!=r[0] for _,r in X)} | {sum(r[0]=='ok'!=r[1] for _,r in X)} | {sum(r[0]!=r[1] and 'ok' not in r[:2] for _,r in X)} | {sum(r[2]=='ok'==r[1] for _,r in X) if '--never' in O else '-'} |")
for w,f in(('lost',lambda r:r[1]=='ok'!=r[0]),('new',lambda r:r[0]=='ok'!=r[1]),('diagnostic',lambda r:r[0]!=r[1] and 'ok' not in r[:2]),('crash',lambda r:any('CRASH' in y for y in r))): print(w,[(*l,*r[:2]) for l,r in zip(L,R) if f(r)][:12])
