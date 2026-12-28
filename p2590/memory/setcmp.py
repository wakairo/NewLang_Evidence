# setcmp.py BASE OLD NEW OUT : exit, first diagnostic, seconds and peak MB of three compilers
import sys,glob,os,re,subprocess,time,json
from multiprocessing import Pool
X=[os.path.abspath(x) for x in sys.argv[1:4]]
def one(f):
    r=[]
    for x in X:
        t=time.time(); p=subprocess.Popen([x,'--check',f],stdout=subprocess.DEVNULL,stderr=subprocess.PIPE); e=p.stderr.read(); _,s,u=os.wait4(p.pid,0); p.returncode=0
        r.append((os.waitstatus_to_exitcode(s),e.decode(errors='replace'),round(u.ru_utime+u.ru_stime,3),u.ru_maxrss//1024))
    return f,r
if __name__=='__main__':
    F=[f for g in ('tset2/out/*.nl','r19/*/*.nl','r18/*/*.nl','mixs/*.nl','c19/*.nl','up/tests/**/*.nl','up/examples/**/*.nl','up/docs/**/*.nl','up/evidence/**/*.nl','big*.nl') for f in glob.glob(g,recursive=True) if 'words.nl' not in f]
    R=Pool(3).map(one,F,2); json.dump(R,open(sys.argv[4],'w'))
    print(len(R),'accepted base/old/new',[sum(r[i][0]==0 for _,r in R) for i in range(3)])
    d=[(f,r[1][:2],r[2][:2]) for f,r in R if r[1][:2]!=r[2][:2]]; print('old and new differ',len(d),str(d[:4])[:900])
    q=[(f,r) for f,r in R if r[2][0]]
    print('refused seconds',[round(sum(r[i][2] for _,r in q),1) for i in range(3)])
    bad=[(f,[x[3] for x in r]) for f,r in q if r[2][3]>max(256,2*r[0][3])]; print('memory over the line',bad)
    slow=sorted(((r[2][2]-r[1][2],f,[x[2] for x in r]) for f,r in q),reverse=True)[:6]; print('slower',slow)
    print('largest',sorted(((r[2][3],f,[x[3] for x in r]) for f,r in q),reverse=True)[:6])
