import subprocess,glob,os,sys
from concurrent.futures import ThreadPoolExecutor
fs=subprocess.run(['git','ls-files','*.nl'],cwd='/home/user/w/wt_a',capture_output=True,text=True).stdout.split()
def f(p):
    q='/home/user/w/wt_a/'+p; n=os.path.getsize(q)
    if n<400 or n>30000: return
    b=open(q,'rb').read()
    if b.count(b'fn ')<3 or b.count(b'\n')<15: return
    try: r=subprocess.run(['/home/user/w/d18/b/newlangc','--check',q],capture_output=True,timeout=3)
    except Exception: return
    if r.returncode==0: return p
with ThreadPoolExecutor(4) as e: o=[x for x in e.map(f,fs) if x]
open('/home/user/w/d18/pool.txt','w').write('\n'.join(o)); print(len(o))
