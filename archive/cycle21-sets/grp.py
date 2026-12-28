import collections,sys
def rd(f): return {tuple(l.split('\t')[:2]):l.rstrip('\n').split('\t') for l in open(f'{f}')}
a,b=rd(sys.argv[1]),rd(sys.argv[2])
G=collections.defaultdict(lambda:[0,0])
for k in a:
    if k in b and a[k][4]==b[k][4]: g=G[k[0],b[k][4]=='ok']; g[0]+=float(a[k][7]); g[1]+=float(b[k][7])
print('sums',[(v,round(sum(x[0] for k,x in G.items() if k[1]==v)),round(sum(x[1] for k,x in G.items() if k[1]==v))) for v in(True,False)])
print('groups over 1.2:',[(k,[round(x,1) for x in v]) for k,v in G.items() if v[0]>1 and v[1]>1.2*v[0]])
print('single:',[(k if 'private' not in k[1] else 'p',a[k][7],b[k][7]) for k in a if k in b and float(b[k][7])>1.2*float(a[k][7]) and float(b[k][7])-float(a[k][7])>.5])
print('mem',[(k,a[k][8],b[k][8]) for k in a if k in b and float(b[k][8])>max(256,1.2*float(a[k][8]))])
print('DEAD',sum(v[4]=='DEAD' for v in a.values()),[ (k,b[k][5]) for k in b if b[k][4]=='DEAD' and a[k][4]!='DEAD'])
