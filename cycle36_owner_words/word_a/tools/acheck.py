import subprocess,sys,re,collections,os
from concurrent.futures import ThreadPoolExecutor
B=sys.argv[1]; L=sys.argv[2] if len(sys.argv)>2 else '/home/user/wa/A.txt'
I=sorted({l.split()[0] for l in open(L)}); M=sys.argv[3:]or['--check']
def one(f):
    p=subprocess.run([B,*M,f],capture_output=True,text=True,timeout=300); m=re.search(r'(\d+:\d+)-\S+ error\((\w+)\)\[([A-Z0-9-]+)\]: ?(.*)',p.stderr)
    return f,p.returncode,(m.group(3),m.group(4)) if m else p.stderr[:150] if p.returncode else ''
C=collections.Counter(); R=collections.defaultdict(list)
with ThreadPoolExecutor(8) as e:
    for f,c,w in e.map(one,I):
        s='repo' if '/repo/' in f else 'T'; C[s,c]+=1
        if c: R[s,w].append(f)
print(C)
for k,v in sorted(R.items(),key=lambda z:-len(z[1])): print(len(v),k,v[:2])
