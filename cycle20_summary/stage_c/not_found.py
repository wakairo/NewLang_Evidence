import subprocess,sys,os
from concurrent.futures import ThreadPoolExecutor
fs=open(sys.argv[1]).read().split(); E=dict(os.environ,NF='1'); b='/home/user/w/d18/stat/newlangc'
def r(f):
    try: p=subprocess.run([b,'--check',f],capture_output=True,timeout=100,env=E,text=True)
    except subprocess.TimeoutExpired: return f,None
    return f,(p.returncode,p.stderr.count('NOTFOUND'),p.stderr.count('note[UNENTERED'))
n=u=0
with ThreadPoolExecutor(4) as x:
    for f,o in x.map(r,fs):
        if o and o[2]: u+=1
        if o and o[1]: n+=1; print(f,*o)
print('with NOTFOUND',n,'with notes',u)
