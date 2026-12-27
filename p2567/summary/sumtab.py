import json,sys,collections
R=[json.loads(x) for x in open(sys.argv[1])]
ok=[r for r in R if r['FF'][0]==0]
print('programs',len(R),'accepted',len(ok),'with calls',sum(bool(r['calls']) for r in ok))
sig=lambda r:r['calls'] and not (set(r['calls'])-{'summary'})
for l in ['11','01','10','00']:
    print(l,'keep',sum(r[l][0]==0 for r in ok),'keep among with-calls',sum(r[l][0]==0 for r in ok if r['calls']),'lost',collections.Counter(r[l][1] for r in ok if r[l][0]!=0).most_common(12))
    print('  new accept',collections.Counter(r['FF'][1] for r in R if r['FF'][0]!=0 and r[l][0]==0).most_common(12), 'crash',sum(r[l][0] not in(0,3,2,4,1) for r in R),'other code',sum(r['FF'][0]!=0 and r[l][0]!=0 and r['FF']!=r[l] for r in R))
c=collections.Counter()
for r in ok:c.update(r['calls'])
print('calls',c)
print('programs whose calls are all in the form',sum(bool(sig(r)) for r in ok))
print('programs by outside reason',collections.Counter(k for r in ok for k in r['calls']))
for s in sorted({r['set'] for r in ok}):
    q=[r for r in ok if r['set']==s];print(s,len(q),*[l+'='+str(sum(r[l][0]==0 for r in q)) for l in ['11','01','10','00']])
