import subprocess,sys,collections
sys.path.insert(0,'.')
T='/home/user/NewLang_Compiler/'
F=[T+f for f in subprocess.run(['git','-C',T,'ls-files','*.nl','*.pank'],capture_output=True,text=True).stdout.split()]
from concurrent.futures import ThreadPoolExecutor as E
def one(f):
    r=[]
    for b in sys.argv[1:]:
        c=subprocess.run([b,'--check',f],capture_output=True).returncode;g=subprocess.run([b,f],capture_output=True);r.append(c==0 and g.returncode!=0)
    return f.replace(T,''),r
with E(4) as e:R=list(e.map(one,F))
for i in range(len(sys.argv)-1):print(len(R),'accepted without C:',sum(r[i] for _,r in R))
if len(sys.argv)==3:print('new',[f for f,r in R if r[1] and not r[0]]);print('gone',[f for f,r in R if r[0] and not r[1]][:60]);print('left',[f for f,r in R if r[1]])
