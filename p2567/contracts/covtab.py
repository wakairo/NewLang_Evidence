import json,sys,collections
R=[json.loads(x) for x in open(sys.argv[1])]
for g in ['set','tests','plain']:
    Q=[r for r in R if r['g']==g];ok=[r for r in Q if r['FF'][0]==0];cal=[r for r in ok if r.get('calls')]
    print('==',g,len(Q),'accepted',len(ok),'with calls',len(cal))
    for k in ['old00','old11','sp11','mix','none','one']:
        print('  ',k,'keeps',sum(r[k][0]==0 for r in ok),'with calls',sum(r[k][0]==0 for r in cal),'lost',collections.Counter(r[k][1] for r in ok if r[k][0]!=0).most_common(5),'new',[(r['n'].split('/')[-1],r['i'],r['FF'][1]) for r in Q if r['FF'][0]!=0 and r[k][0]==0][:6])
    print('   none or one',sum(r['none'][0]==0 or r['one'][0]==0 for r in cal))
    print('   not none: why',collections.Counter(tuple(sorted(set(r['why'])-{'summary'})) or ('precision',) for r in cal if r['none'][0]!=0).most_common(12))
    print('   applied',sum(r['calls'] for r in cal),'summary',sum(r['why'].get('summary',0) for r in cal),'bodies',sum(r['bodies'] for r in cal),'sites',sum(r['sites'] for r in cal),'summary only',sum(r['sumsites'] for r in cal))
