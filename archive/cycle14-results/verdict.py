import json,os,sys,subprocess,collections,re
from multiprocessing import Pool
A='/home/user/NewLang_Evidence/archive/'
G={}
for x in open('/tmp/s13/r/times-g.tsv'):
    n,i,_,_,_,p=x.rstrip('\n').split('\t'); G[n,i]=p=='True'
L=json.load(open('/tmp/s14/sets.json'))
def one(z):
    q=subprocess.run([sys.argv[1],'--check','/dev/stdin'],input=z[2],capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',q.stderr)
    return z[0],z[1],q.returncode,m[1] if m else q.stderr[:50],z[3],z[4],z[2]
if __name__=='__main__':
    W=[]
    for f in L:
        n=('hidden ' if 'hidden' in f else os.path.basename(os.path.dirname(f))+'/')+os.path.basename(f); S={}
        for i,z in enumerate(map(json.loads,open(f))): S[z['source']]=(n,str(z.get('id',i)),z['source'],z.get('expected') if isinstance(z.get('expected'),str) else '',z.get('twin') or '')
        W+=S.values()
    M=[w for w in W if (w[0],w[1]) not in G]; print('all',len(W),'without a base verdict',len(M),flush=True)
    C=collections.Counter()
    with Pool(int(sys.argv[3])) as p, open(sys.argv[2],'w') as o:
        for n,i,rc,code,e,t,s in p.imap_unordered(one,W,8):
            b=G.get((n,i)); k={(True,True):'both',(False,False):'neither',(True,False):'LOST',(False,True):'new',(None,True):'?a',(None,False):'?r'}[b,rc==0]; C[k]+=1; C['odd exit']+=rc not in(0,3)
            if k in('LOST','new'): C[k+' expected '+e+'/'+t]+=1; print(json.dumps([n,i,k,code,e,t,s]),file=o,flush=True)
    print(C)
