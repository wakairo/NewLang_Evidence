# premises over many files: a broken premise of a call that passed; a refused call whose premises all hold
import sys,json,subprocess,collections
from concurrent.futures import ThreadPoolExecutor
B,L,step=sys.argv[1],sys.argv[2],int(sys.argv[3]); off=int(sys.argv[4]) if len(sys.argv)>4 else 0
F=[x.split('\t')[0].strip() for x in open(L)][off::step]
def one(f):
    try: r=subprocess.run([B,'--audit-summaries',f],capture_output=True,text=True,timeout=40)
    except Exception: return f,None
    return f,[json.loads(l) for l in r.stdout.split('\n') if l.startswith('{')]
C=collections.Counter(); ex=collections.defaultdict(list)
with ThreadPoolExecutor(4) as p:
    for f,rows in p.map(one,F):
        if rows is None: C['timeout']+=1; continue
        for x in rows:
            if x.get('assumed') is not None:
                C['functions']+=1
                if x['assumed']: C['functions with premises']+=1; C['unnamed fn']+=any('(no name)' in a for a in x['assumed'])
            if 'premises_held' in x:
                no=[q for q in x.get('premises_not_held',[]) if q[1]!='open']
                k=('passed' if x['passed'] else 'refused',"broken" if no else 'open' if x['premises_open'] else 'held'); C[k]+=1
                key=None
                if k==('passed','broken'): key='passed but broken: '+no[0][1]
                if k==('refused','held'): key='refused and held: '+str(x.get('refused'))
                if k[0]=='refused' and k[1]=='broken': key='named: '+str(x.get('refused'))+' / '+no[0][1]
                if key: C[key]+=1; ex[key].append((f,x['call'],no[:1]))
for k,v in C.most_common(): print(v,k)
for k in ex: print(k,ex[k][:2])
