import subprocess,os,collections,sys
from concurrent.futures import ThreadPoolExecutor
K='/tmp/v9l-b/newlangc'
fs=sys.argv[1:] or [d+'/'+f for d in('/tmp/trk','/tmp/pool') for f in sorted(os.listdir(d))]
def one(f):
    e=subprocess.run([K,'--check',f],capture_output=True).stderr
    return f,b'SHAPED' in e,[l for l in e.split(b'\n') if l.startswith(b'LEAK')]
c=collections.Counter()
with ThreadPoolExecutor(4) as p:
    for f,s,l in p.map(one,fs):
        c['n']+=1; c['shaped']+=s
        if l: c['leak']+=1; print(f,l[:2])
print(dict(c))
