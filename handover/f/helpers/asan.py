import subprocess,os,sys,collections
from concurrent.futures import ThreadPoolExecutor
k=sys.argv[1]; fs=['/tmp/trk/'+f for f in sorted(os.listdir('/tmp/trk'))]
def one(f):
    q=subprocess.run([k,f],capture_output=True); return f,b'AddressSanitizer' in q.stderr or b'LeakSanitizer' in q.stderr
with ThreadPoolExecutor(4) as p: r=list(p.map(one,fs))
b=[f for f,x in r if x]; print(len(r),'ASan報告',len(b),b[:3])
