import json,re
J=json.load(open('times.json'));H=json.load(open('history.json'))
g=J['GCC'];heavy={l.split('\t')[0] for l in open('heavy.txt')}
rb=[l.split('\t') for l in open('/tmp/h/src/.github/ctest-shards/rollback.tsv').read().split('\n')[1:] if l]
drop={r[0] for r in rb if r[0]!=r[1]}
P=re.compile(r'Test\s+#\d+:\s+(\S+)\s+\.+\s*Passed\s+([\d.]+) sec')
early=set()
for f in ('log.Early_coding_GO_ASan__NON-REQUIRED_','log.Early_coding_GO_UBSan__NON-REQUIRED_'):
    e=P.findall(open(f,errors='replace').read()); early|={a for a,_ in e}; print(f,len(e),round(sum(float(b) for _,b in e)))
real={s:d for s,d in H.items() if d and not all(w=='Timeout' for v in d.values() for _,w in v)}
S={'T first (Core)':set(g)-drop,'C new':set(g)-heavy,'Early':early}
for n,s in S.items():
    miss=[h[:8] for h,d in real.items() if not (set(d)&s or any(t not in g and n!='Early' for t in d))]
    print(n,len(s&set(g)),{k:round(100*sum(v for t,v in d.items() if t in s or (t not in g and n!='Early'))/sum(d.values())) for k,d in J.items()},'miss',len(miss),miss[:40])
print('drop in heavy',len(drop&heavy))
