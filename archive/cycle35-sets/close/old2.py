import glob,subprocess,re,random,collections,tempfile,os
from concurrent.futures import ThreadPoolExecutor
O='/tmp/t35/old/cycle35_premises/old-route'; R='/tmp/w/p0len/'
def e(c,f):
    s=open(f,errors='replace').read(); lib='export(c)' in s or 'extern(c)' in s
    with tempfile.TemporaryDirectory() as d:
        open(d+'/e.h','w').close(); a=['--emit-c-library','l',*(['--c-header','e.h'] if 'extern(c)' in s else []),f] if lib else [f]
        try: p=subprocess.run(['/tmp/s19/'+c,*a],cwd=d,capture_output=True,text=True,timeout=20)
        except subprocess.TimeoutExpired: return 'slow',None
        t=p.stdout+''.join(open(x).read() for x in sorted(glob.glob(d+'/l*'))); m=re.search(r'\[([A-Z0-9-]+)\]',p.stderr); return (p.returncode,m[1] if p.returncode and m else ''),t
def chk(c,f): return subprocess.run(['/tmp/s19/'+c,'--check',f],capture_output=True).returncode
L=[R+l.strip() for l in open(O+'/repo-23.txt')]+sorted(glob.glob(O+'/random-76/*.nl')); miss=[l for l in L if not os.path.exists(l)]; L=[l for l in L if l not in miss]
0 and print('list',len(L),'missing',len(miss),collections.Counter((chk('p3',f),e('p3',f)[0][0],chk('z1',f),e('z1',f)[0],'without the old route',e('z1o',f)[0]) for f in L).most_common())
S=[l for l in sorted(glob.glob(R+'tests/**/*.nl',recursive=True))]; G=sorted(glob.glob('/tmp/t20/C/**/*.nl',recursive=True)); random.seed(1); S+=random.sample(G,3000)
def d(f): x,y=e('z1',f),e('z1o',f); return 'C the same' if x==y and x[0][0]==0 else 'refused the same' if x==y else 'C text differs' if x[0]==y[0] else f'DIFF {x[0]} {y[0]}'

n=len(S)-3000
with ThreadPoolExecutor(4) as P: r=list(P.map(d,S))
for nm,a in(('repository',r[:n]),('sets, 3,000 drawn',r[n:])): print(nm,len(a),{k:sum(x==k for x in a) for k in('C the same','C text differs')})
D=[f for f,x in zip(S,r) if x=='C text differs']; print([x for x in r if x.startswith('DIFF (0') or x.endswith("(0, '')") and x.startswith('DIFF')][:5]); random.seed(2); open('/tmp/t35/olddiff.txt','w').write('\n'.join(random.sample(D,150))+'\n')
