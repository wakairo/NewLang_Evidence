# cells.py EXE OUT : largest inquiry and exit, for every source at hand
import sys,json,glob,os,re,subprocess,tempfile
from multiprocessing import Pool
X=sys.argv[1]
def run(a):
    n,s=a
    with tempfile.NamedTemporaryFile('w',suffix='.nl',dir='/tmp/m/x_cells') as f:
        f.write(s); f.flush()
        try: p=subprocess.run([X,'--check',f.name],stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,timeout=300,text=True,errors='replace')
        except subprocess.TimeoutExpired: return n,-9,0,0,0
    c=[tuple(map(int,m)) for m in re.findall(r'CELLS (\d+) (\d+) (\d) (\d+)',p.stderr)]
    return n,p.returncode,max([x[0] for x in c],default=0),max([x[0] for x in c if x[2]],default=0),max([x[1] for x in c],default=0)
if __name__=='__main__':
    os.makedirs('/tmp/m/x_cells',exist_ok=True)
    Z=[]
    for f in glob.glob('sets/*.jsonl'):
        for i,l in enumerate(open(f)):
            d=json.loads(l)
            if 'source' in d: Z.append((f'{f}:{i}',d['source']))
    for g in ('tset2/out/*.nl','r19/*/*.nl','r18/*/*.nl','mixs/*.nl','c19/*.nl','up/tests/**/*.nl','up/examples/**/*.nl','big*.nl','pico2.nl','i/*.nl'):
        for f in glob.glob(g,recursive=True): Z.append((f,open(f,errors='replace').read()))
    print(len(Z))
    R=[]
    with Pool(4) as p:
        for r in p.imap_unordered(run,Z,4): R.append(r)
    json.dump(R,open(sys.argv[2],'w'))
    for name,k in (('accepted',lambda e:e==0),('refused',lambda e:e!=0)):
        q=sorted((r for r in R if k(r[1])),key=lambda r:-r[2])
        print(name,len(q))
        for r in q[:14]: print(' ',r)
