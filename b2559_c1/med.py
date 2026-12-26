import sys,collections,statistics
d=collections.defaultdict(list)
for l in open(sys.argv[1]):
    v,i,t=l.rstrip().split('\t'); cc,v=v.split(); d[cc,i,v].append(float(t))
for (cc,i,v),t in sorted(d.items()):
    m=statistics.median(t); print(cc,i,v,'%.1f'%m,'%.2f'%(m/statistics.median(d[cc,i,'c0'])),sep='\t')
