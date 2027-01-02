import subprocess
from concurrent.futures import ThreadPoolExecutor
fs=open('/home/user/corpusT.txt').read().split()+open('/home/user/corpus36.txt').read().split()
def one(f): return f,[(lambda r:(r.returncode,r.stderr))(subprocess.run(['/home/user/'+b,'--check',f],capture_output=True)) for b in('build/a0','build/worda/newlangc')]
with ThreadPoolExecutor(4) as e: d=[f for f,(a,b) in e.map(one,fs) if a!=b]
print('--check',len(fs),'differs',len(d),d[:5])
