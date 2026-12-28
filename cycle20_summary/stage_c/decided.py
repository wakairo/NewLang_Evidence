import subprocess,sys
from concurrent.futures import ThreadPoolExecutor
fs=open(sys.argv[1]).read().split()
def r(f):
    try: p=subprocess.run(['/home/user/w/d18/stat/newlangc','--check',f],capture_output=True,timeout=100)
    except subprocess.TimeoutExpired: return None
    for l in p.stderr.splitlines():
        if l.startswith(b'STAT'): return p.returncode,list(map(int,l.split()[1:]))
T=[0]*10;th=thd=n=ok=full=fullok=0
with ThreadPoolExecutor(4) as x:
    for o in x.map(r,fs):
        if not o: continue
        n+=1; c,v=o
        if c==0 and v[10]: th+=1; thd+=v[0]+1; continue
        for i in range(10): T[i]+=v[i]
        if c==0: ok+=1; fullok+= v[1]==v[0] and not v[4] and not v[9]
print(sys.argv[1],'units',n,'accepted',ok,'accepted without any body',fullok)
print('accepted by the ordinary check after all was thrown away',th,'definitions seen',thd)
print(dict(zip('told noopen callers callers_noopen returned refused calls_told calls_open calls_in_returned specialized'.split(),T)))
