import sys,collections
U=['add','sub','uadd','conv','index','div','udiv']; r=collections.defaultdict(dict)
S={}
for l in open(sys.argv[1]):
    n,a,b=l.split(None,2); c,u=n.rsplit('.',1); b=b.strip()
    r[c][u]='ok' if b=='0 0' else a+':'+b
for c in r:
    print('%-14s'%c,*['%-3s'%('ok' if r[c].get(u)=='ok' else S.setdefault(r[c].get(u),'%d'%(len(S)+1))) for u in U])
print('cols',U); [print(v,k) for k,v in S.items()]
