"""診断の名前と種類（semantic / precision / unsupported / …）を、ソースと、集合を流した結果から集める。usage: codes35.py ソースのフォルダ newlangc"""
import re,glob,sys,collections,subprocess,os
from concurrent.futures import ThreadPoolExecutor
SRC,K=sys.argv[1:3]; sys.argv=['x',K]; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import stage35
N={'SEMANTIC_ERROR':'semantic','ANALYSIS_PRECISION_LIMIT':'precision','SEMANTIC_UNSUPPORTED':'unsupported','RESOURCE_LIMIT':'resource','INTERNAL_ERROR':'internal'}
CO=r'"([A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+)"'; S=collections.defaultdict(set); R=collections.defaultdict(collections.Counter); ALL=set(); M={}
for f in sorted(glob.glob(SRC+'/src/*.[ch]')):
    s=open(f).read(); ALL|=set(re.findall(CO,s))
    for m in re.finditer(r'NL_CHECK_('+'|'.join(N)+r')\b',s):
        t=s[m.end():m.end()+400].split(';')[0]; c=re.search(CO+r',?\s*((?:"[^"]*"\s*)*)',t)
        if c: S[c[1]].add(N[m[1]]); M.setdefault(c[1],re.sub(r'"\s*"','',c[2]).strip().strip('"'))
P=[w for w in stage35.load('dir:/tmp/trk')+stage35.load('dir:/tmp/pool')]+sum([stage35.load(w) for w in('premise','rights','neg','py:hand35','rand:1:1500','nest:1:3000','fin:1:1500','heap:1:3000','loop:1:1500','shared:1:1500')],[])
def go(t): return subprocess.run([K,'--check','/dev/stdin'],input=t[1],capture_output=True,text=True).stderr.split('\n')[0]
with ThreadPoolExecutor(4) as e:
    for l in e.map(go,P):
        m=re.search(r'error\((\w+)\)\[([A-Z0-9-]+)\]: (.*)',l)
        if m: R[m[2]][m[1]]+=1; M.setdefault(m[2],m[3])
for c in sorted(ALL|set(R)):
    k=S[c]|set(R[c]); print('\t'.join([c,','.join(sorted(k)) or '?',str(sum(R[c].values())),M.get(c,'')[:110]]))
