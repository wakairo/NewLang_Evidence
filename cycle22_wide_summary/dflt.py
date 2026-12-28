import subprocess,sys,re
from concurrent.futures import ThreadPoolExecutor as T
L=[l.strip() for l in open('/tmp/all.u')]
L=[f for f in L if 'fn main(' not in open(f,errors='replace').read()]
def r(b,f):
    try:p=subprocess.run([b,f],stdout=-3,stderr=-1,text=True,errors='replace',timeout=60)
    except subprocess.TimeoutExpired:return 't'
    return p.returncode,re.findall(r'\[([A-Z0-9-]+)\]',p.stderr)[:1]
from collections import Counter
with T(4) as t:
    o=list(t.map(lambda f:(r('/tmp/nmain',f),r('/tmp/nfix2',f)),L))
print(len(L),Counter(map(str,(x for x in o if x[0]!=x[1]))))
