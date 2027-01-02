"""Every call that the source of an accepted program writes has a line in the audit."""
import sys,json,subprocess,pathlib,collections
sys.argv,A=['x','','','/tmp'],sys.argv
src=open('/tmp/tc/calls.py').read().split('def run(')[0]; exec(src)
from concurrent.futures import ThreadPoolExecutor
b,lst,k=A[1],A[2],int(A[3]); I=[l.strip() for l in open(lst)][::k]
def one(f):
    t=pathlib.Path(f).read_text(errors='replace')
    if subprocess.run([b,'--check',f],capture_output=True).returncode: return f,None,None,0
    p=subprocess.run([b,'--audit-summaries',f],capture_output=True,text=True); L=[json.loads(x) for x in p.stdout.split('\n') if x.startswith('{')]
    S=sites(t); raw=pathlib.Path(f).read_bytes(); a={l['place'] for l in L if 'call' in l and l.get('place')}
    i=set()
    for l in L:
        if 'inside' in l: i.add(l['place'])
    return f,len(S),[(p,S[p]) for p in S if p not in a],[(p,S[p]) for p in S if p not in a|i]
n=c=nc=0; miss=[]
with ThreadPoolExecutor(3) as E:
    for f,s,x,y in E.map(one,I):
        if s is None: continue
        n+=1; c+=s; nc+=len(x); miss+=[(f,*m) for m in y]
print('programs',n,'calls',c,'no call line',nc,'no line at all',len(miss)); [print(m) for m in miss[:25]]
