import importlib.util,os,subprocess
from multiprocessing import Pool
s=importlib.util.spec_from_file_location('triples','/tmp/m/trip/triples.py'); m=importlib.util.module_from_spec(s); s.loader.exec_module(m)
P=[p for p in m.programs() if p[0].endswith('/right')]
def one(k):
    n=f'/tmp/m/trip/p{k}.nl'; open(n,'w').write(P[k][1][0]); r=subprocess.run(['/tmp/m/bend/newlangc','--check',n],capture_output=True,text=True); os.remove(n); return P[k][0],r.returncode,r.stderr[-150:]
if __name__=='__main__':
    R=Pool(4).map(one,range(len(P)),8); print(len(R),'accepted',sum(r[1]==0 for r in R)); [print(r) for r in R if r[1]]
