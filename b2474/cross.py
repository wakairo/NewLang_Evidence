"""Dangerous rows: intervention result (cause.py) against where the stop lies relative to the oracle's faulty operation."""
import json,csv,collections,re,contextlib,io,sys
with contextlib.redirect_stdout(io.StringIO()): import dead
for tag,res in(('base','../r-base/results.tsv'),('proto','../r-proto/results.tsv')):
    K={r[0]:r for r in json.load(open(f'cause-{tag}.json'))}; C=collections.Counter()
    for r in csv.DictReader(open(res),delimiter='\t'):
        if r['outcome']!='bad-other': continue
        t=open(f"/home/user/w/archive/cycle7/b-frozen-inputs/corpus/{r['seed'][:2]}/{r['seed']}.nl").read().split('\n'); l,c=map(int,r['pos'].split(':')[:2])
        k=re.findall(r'\blet ([a-z]\d+_?) = ',t[l-1][:c])[-1]; b=dead.sites(r['seed']); q=K[r['seed']]
        C[(q[1],'+'.join(sorted(set(q[3]))) or 'not isolated','+'.join(sorted(b[k])) if k in b else 'before it')]+=1
    print(tag); [print('  ',v,k) for k,v in sorted(C.items(),key=lambda x:-x[1])]
R=lambda p:{r['seed']:r['outcome'] for r in csv.DictReader(open(p),delimiter='\t')}
b=R('../r-base/results.tsv')
for n,p in(('24 lines','../r-proto'),('+domain','../v/dom'),('+domain +read','../v/all2')):
    x=R(p+'/results.tsv'); print(n,collections.Counter((b[s],x[s]) for s in b if b[s]!='oracle-cap'))
