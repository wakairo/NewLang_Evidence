"""Which programs use each entry of the old route, and which cannot write C when entries are stopped? usage: route.py TREE COMPILER"""
import subprocess,os,re,sys,tempfile,collections
from concurrent.futures import ThreadPoolExecutor as E
T,B=sys.argv[1]+'/',sys.argv[2]
F=subprocess.run(['git','-C',T,'ls-files','*.nl'],capture_output=True,text=True).stdout.split()
def run(p,sup=0):
    q=subprocess.run([B,p],capture_output=True,env=dict(os.environ,NLROUTE='1',NLSUP=str(sup)));e=q.stderr.decode(errors='replace')
    if q.returncode:
        c=re.findall(r'\w+\)\[([^]]+)\]',e);return 'X:'+(c[0] if c else '?'),b''
    r=[a for a,b in re.findall(r'ROUTE (site\d) (\w+)',e) if b=='ok'];return r[-1] if r else 'ordinary',q.stdout
def one(f):
    t=open(T+f,errors='replace').read();a,c=run(T+f)
    if a[0]=='X':return f,a
    s=[run(T+f,m)[0] for m in(2,4,8,16)];x,d=run(T+f,30)
    return f,a,'LiveTail' if re.search(r'\bLiveTail\b',re.sub('//.*','',t)) else '-','loan_read_ptr' if 'loan_read_ptr' in t else '-','ref_from_ptr' if 'ref_from_ptr' in t else '-',*s,x,'same' if c==d else 'diff'
with E(3) as e:Z=list(e.map(one,F))
R=[x for x in Z if len(x)>2]
open('route.tsv','w').write('\n'.join('\t'.join(x) for x in R)+'\n')
print(len(Z),'files;',len(R),'write C')
print('uses',collections.Counter(x[1] for x in R))
for i,n in enumerate((1,2,3,4)):print('stop only',n,'-> cannot write:',sum(x[5+i][0]=='X' for x in R))
A=[x for x in R if x[9][0]=='X'];print('stop all -> cannot write:',len(A),collections.Counter((x[1],*x[2:5],x[9]) for x in A))
print('use an entry, still write when all stopped:',collections.Counter((x[1],x[2]) for x in R if x[1]!='ordinary' and x[9][0]!='X'))
print('no entry but output differs:',sum(x[1]=='ordinary' and x[10]!='same' for x in R))
