import json,re,difflib,collections,os
C=json.load(open('/tmp/o/coll.json'));K=json.load(open('/tmp/o/K.json')); R={x[0] for x in json.load(open('/tmp/o/R.json'))}
oom={s for n,v in json.load(open('/tmp/o/oom.json')) for s in v if n in R}
W='/tmp/w/o1/tests/'
def rd(s): return open(C[s]['src'],'rb').read().decode('latin-1')
name={};out=[];lines={}
T=[s for s in K if C[s]['tree']]
for s in T: name[s]=C[s]['tree'].removeprefix('tests/'); assert C[s]['tree'].startswith('tests/'),C[s]['tree']
G=sorted((s for s in K if not C[s]['tree']),key=lambda s:(sorted(t for t in C[s]['tests'] if t in R)[0],len(rd(s)),s))
n=collections.Counter()
for s in T: 
    t=rd(s)
    lines[s]=t.split('\n')
idx=collections.defaultdict(set)
def add(s):
    for l in set(lines[s]):
        if len(l)>12: idx[l].add(s)
for s in list(lines): add(s)
def delta(old,new):
    r=[]
    for tag,i,j,a,b in difflib.SequenceMatcher(None,old,new,False).get_opcodes():
        if tag!='equal': r.append('@%d %d\n'%(i,j)+''.join('|'+l+'\n' for l in new[a:b]))
    return ''.join(r)
for s in G:
    t=[t for t in C[s]['tests'] if t in R]; p=re.match(r'p\d+|[a-z]+(_[a-z]+)?',sorted(t)[0])[0]; n[p]+=1; name[s]=f'{p}-{n[p]}'
    new=rd(s); new=new.split('\n')
    c=collections.Counter(x for l in set(new) for x in idx.get(l,()))
    best=min([(delta([''],new),None)]+[(delta(lines[x],new),x) for x,_ in c.most_common(6)],key=lambda z:len(z[0]))
    out.append(f"=== {name[s]} from {name[best[1]] if best[1] else 'nothing'}\n{best[0]}"); lines[s]=new; add(s)
open(W+'p2596/kept_programs','wb').write(''.join(out).encode('latin-1'))
L=[]
for s in T+G:
    b=C[s]['base'];v=[x for x in b[3] if not 2**40<=x<2**48]; r=C[s]['new']
    L.append('\t'.join([name[s],str(r[0]),r[1] or '-',str(r[2]),' '.join(map(str,v))]+(['oom'] if s in oom and r[2] in(0,-6) else [])))
open(W+'p2596/kept.tsv','w').write('\n'.join(sorted(L))+'\n')
json.dump(name,open('/tmp/o/kname.json','w'))
