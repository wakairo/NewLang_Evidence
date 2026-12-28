# moved.py : programs of mix.py that both compilers refuse at another place. Is the new place of an operation that some run breaks?
import sys,random,re,subprocess,tempfile,glob
sys.path.insert(0,'/tmp/m/tset/archive/cycle19-scale'); import mix
from multiprocessing import Pool
B,N=sys.argv[1:3]
def g(i):
    t=mix.G(random.Random(i)).program(); f=tempfile.mktemp(suffix='.nl'); open(f,'w').write(t); o=[]
    for v in(B,N):
        q=subprocess.run([v,'--check',f],capture_output=True,text=True); o.append((q.returncode,re.sub(r'^.*?nl:','',q.stderr.split('\n')[0])[:60]))
    if not(o[0][0] and o[1][0]) or o[0]==o[1]: return None
    k,x=mix.oracle(t); at=[]
    for r,e in o:
        l,c=map(int,re.match(r'(\d+):(\d+)',e).groups()); at.append(t.split('\n')[l-1][max(0,c-12):c+24])
    return i,o,k,x if k!='fine' else '',at
if __name__=='__main__':
    with Pool(3) as p: X=[x for x in p.map(g,[int(s)*1000000+i for s in sys.argv[3].split(',') for i in range(300)],8) if x]
    print(len(X))
    for x in X: print(x[0],x[2],x[3],'\n   main',x[1][0][1],'|',x[4][0],'\n   new ',x[1][1][1],'|',x[4][1])
