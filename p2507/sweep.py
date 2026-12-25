import subprocess,sys,glob,os
from concurrent.futures import ThreadPoolExecutor
os.chdir('/home/user/NewLang_Compiler')
F=[f for f in subprocess.run(['git','ls-files','*.nl'],capture_output=True,text=True).stdout.split() if 'p2507' not in f]
def r(c,f):
    try: q=subprocess.run([c,f],capture_output=True,timeout=120); return q.returncode,q.stdout,q.stderr
    except subprocess.TimeoutExpired: return 'T',b'',b''
def one(f):
    a,b=r('/home/user/w/base',f),r('/home/user/w/b/newlangc',f)
    return None if a==b else (f,a[0],b[0],a[1]==b[1],a[2][-160:],b[2][-160:])
with ThreadPoolExecutor(3) as e: D=[d for d in e.map(one,F) if d]
print(len(F),len(D))
for d in D[:int(sys.argv[1])]: print(*d)
