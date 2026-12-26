"""Programs that write C, but not after an unrelated function is added.  usage: add7.py TREE COMPILER"""
import subprocess,sys,os,tempfile
from concurrent.futures import ThreadPoolExecutor as E
T,B=sys.argv[1]+'/',sys.argv[2];A='\nfn zz_added(a: usize) -> usize { a }\n'
def one(l):
    f=l.split('\t')[0]
    with tempfile.TemporaryDirectory() as d:
        p=d+'/p.nl';open(p,'w').write(open(T+f).read()+A)
        r=[subprocess.run([B,*m,p],capture_output=True).returncode for m in(['--check'],[])]
    return f,r
with E(2) as e:R=list(e.map(one,open('route.tsv')))
b=[x for x in R if x[1]!=[0,0]];print(len(R),len(b),*b,sep='\n')
