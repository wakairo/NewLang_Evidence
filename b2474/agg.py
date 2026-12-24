import json,glob,collections
R=[r for f in glob.glob('cs*.json') for r in json.load(open(f))]
print(len(R))
for o in('check-stop','bad-other'):
    S=[r for r in R if r[2]==o]
    for full in(True,False):
        T=[r for r in S if r[3]==full]
        print(o,'all paths' if full else 'sampled',len(T),collections.Counter('all ok' if set(r[5])=={'ok'} else ' '.join(sorted(k for k in r[5] if k!='ok')) for r in T).most_common(12))
