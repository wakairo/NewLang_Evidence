import sys,re,collections
r=[l.rstrip('\n').split('\t') for l in open(sys.argv[1]+'/res')]
print(len(r),collections.Counter((x[0],x[2],x[3]) for x in r))
n=o=0;big=[]
def nm(t): 
    t=re.sub(rb'sha256:[0-9a-f]+',b'',t); return re.sub(rb'([0-9a-f]{14})[no]\b',rb'\1',t)
cd=[]
for x in r:
    a,b=float(x[4]),float(x[5]); n+=a;o+=b
    if a>1.2*b and a>.3: big.append((a/b,a,b,x[2],x[9],x[10][:150]))
    if x[1]=='C' and x[0]=='same':
        p=f'{sys.argv[1]}/{x[8]}'
        if nm(open(p+'.n.c','rb').read())!=nm(open(p+'.o.c','rb').read()): cd.append((x[8],x[9],x[10][:120]))
print(f'time new {n:.0f} old {o:.0f}')
for k in ('3','0','4'): print(k,sum(float(x[4]) for x in r if x[3]==k),sum(float(x[5]) for x in r if x[3]==k))
print('tried',sum(1 for x in r if len(x)>10 and x[10]),'wide told',sum('search=1 passes=1' in x[-1] for x in r))
print('real C differences',len(cd)); print(*cd[:6],sep='\n')
open(sys.argv[1]+'/cd','w').write('\n'.join('\t'.join(c) for c in cd))
for b in sorted(big,reverse=True)[:12]: print('%.2f %.2f %.2f %s %s %s'%b)
for x in [x for x in r if x[0]!='same'][:15]: print(x[:4],x[8:])
