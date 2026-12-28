import subprocess,glob,sys,os,collections,re
from multiprocessing import Pool
W='/home/user/w/wt_c19/'
fs=[W+f for f in subprocess.run(['git','ls-files','*.nl'],cwd=W,capture_output=True,text=True).stdout.split()]+sorted(glob.glob('tt/archive/**/*.nl',recursive=True))+sorted(glob.glob('tt/all/*.nl'))
def r(b,f):
    try: p=subprocess.run([b,'--errors=some',f],capture_output=True,timeout=300)
    except subprocess.TimeoutExpired: return 'timeout',b'',b''
    return p.returncode,p.stderr,re.sub(rb'[0-9a-f]{32,64}',b'H',p.stdout)
def g(f):
    a,b=r('c19/newlangc',f),r('s96/newlangc',f); return f,a[:2],b[:2],a[2]==b[2]
if __name__=='__main__':
    with Pool(4) as P: R=P.map(g,fs,16)
    bad=[x for x in R if x[1]!=x[2] or not x[3]]; print(len(R),'accepted',sum(x[2][0]==0 for x in R),'differ',len(bad),'newly accepted',sum(x[2][0]==0!=x[1][0] for x in bad),'lost',sum(x[1][0]==0!=x[2][0] for x in bad))
    for x in bad[:40]: print(x[0],x[1][0],x[2][0],x[3],x[1][1][:160],x[2][1][:160])
