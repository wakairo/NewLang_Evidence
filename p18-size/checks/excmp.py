import sys,subprocess,importlib,collections
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'/tmp/p18/ext')
mod,S,C=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); m=importlib.import_module(mod)
def one(s):
    t=m.program(s); r=[subprocess.run([x,'--check','/dev/stdin'],input=t,capture_output=True,text=True) for x in('/tmp/p18/nl_5c','/tmp/p18/nl_B')]
    return s,r[0].returncode,(r[0].returncode,r[0].stderr)==(r[1].returncode,r[1].stderr),r[1].returncode
with ThreadPoolExecutor(2) as p: R=list(p.map(one,range(S,S+C)))
print(mod,collections.Counter(x[1:3] for x in R),[x for x in R if not x[2]][:5])
