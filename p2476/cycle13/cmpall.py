import subprocess
from concurrent.futures import ThreadPoolExecutor as E
F=subprocess.run(['git','-C','/tmp/m13','ls-files','*.nl'],capture_output=True,text=True).stdout.split()
def g(f):
    r=[]
    for b in('./nl','./nlo'):
        q=subprocess.run([b,'/tmp/m13/'+f],capture_output=True);r.append((q.returncode,q.stdout,q.stderr))
    return f,r[0]==r[1],r[0][0],r[1][0]
with E(4) as e:D=[x for x in e.map(g,F) if not x[1]]
print('all .nl with a changed output or answer:',len(D),D[:20])
