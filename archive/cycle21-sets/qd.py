import sys,collections
def rd(f): return {tuple(l.split('\t')[:2]):l.rstrip('\n').split('\t') for l in open(f'{f}')}
a,b=rd(sys.argv[1]),rd(sys.argv[2]); print(len(a),len(b))
L=[k for k in a if k in b and a[k][4]=='ok' and b[k][4]!='ok']; N=[k for k in a if k in b and a[k][4]!='ok' and b[k][4]=='ok']; D=[k for k in a if k in b and a[k][4]!='ok' and b[k][4]!='ok' and a[k][4:7]!=b[k][4:7]]
print('LOST',len(L),L[:5]); print('NEW',len(N),N); print('diag',len(D),[(k,a[k][4:7],b[k][4:7]) for k in D[:8] if 'private' not in k[1]])
for v in('ok','no'):
    S=[k for k in a if k in b and (a[k][4]=='ok')==(b[k][4]=='ok')==(v=='ok') and (a[k][4]=='ok')==(v=='ok')]; x,y=sum(float(a[k][7]) for k in S),sum(float(b[k][7]) for k in S); print(v,len(S),round(x),round(y),round(y/x,2))
