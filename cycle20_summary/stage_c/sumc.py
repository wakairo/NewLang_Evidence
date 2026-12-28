"""Stage C: verdicts with NL_SUM=only|back against main, over a list. Usage: sumc.py LIST OUT [main-verdict-cache]"""
import sys,os,subprocess,collections,re,json
from concurrent.futures import ThreadPoolExecutor
BIN=os.environ.get('SUMBIN','s97/newlangc')
D='/home/user/w/d18/'; files=[l.strip() for l in open(sys.argv[1])]
cache=sys.argv[3] if len(sys.argv)>3 else None
C=json.load(open(cache)) if cache and os.path.exists(cache) else {}
def r(b,f,m=None):
    e=dict(os.environ)
    if m: e.update(NL_SUM=m.split('+')[0],NL_SUM_WHY='1')
    if m and '+' in m: e.update(NL_SUM_ENTRY='1')
    try: p=subprocess.run([D+b,'--check',f],capture_output=True,text=True,errors='replace',env=e,timeout=300)
    except subprocess.TimeoutExpired: return 99,'timeout'
    return p.returncode,p.stderr
def g(f):
    if f not in C: C[f]=list(r('m20/newlangc',f))
    a=C[f]; o=r(BIN,f,'only'); b=r(BIN,f,'back'); n=r(BIN,f,'back+'); return f,a,o,b,n
T=collections.Counter(); why=collections.Counter(); S=collections.Counter(); out=open(sys.argv[2],'w')
strip=lambda s:'\n'.join(l for l in s.split('\n') if not l.startswith('SUM '))
with ThreadPoolExecutor(4) as x:
    for f,a,o,b,n in x.map(g,files):
        T['main %d only %d back %d entry %d'%(a[0],o[0],b[0],n[0])]+=1
        m=re.search(r'SUM total decided (\d) back (\d+) applied (\d+) opened (\d+)',b[1])
        if m and a[0]==0:
            S['applied']+=int(m[3]); S['opened']+=int(m[4]); S['back']+=int(m[2]); S['programs']+=1; S['programs with calls']+=int(m[3])+int(m[4])>0
            S['never opened']+=int(m[4])==0 and int(m[2])==0 and int(m[3])>0
        if a[0]==0 and strip(b[1])!=a[1]: T['accepted, other notes']+=1; out.write('NOTES '+f+'\n')
        if a[0]==0 and o[0]:
            k=re.search(r'\[([A-Z0-9-]+)\]',strip(o[1])); w=re.search(r'SUM (\S+) pass 0 (\S+)',o[1]); why[k[1] if k else o[1][:80]]+=1; out.write('LOST %s %s\n'%(f,w and w[2]))
        if (a[0]==0)!=(n[0]==0): out.write('ENTRY %s %d %d %s\n'%(f,a[0],n[0],strip(n[1])[:200].replace('\n',' ')))
        if a[0] and not o[0]: out.write('NEW-ONLY %s\n'%f)
        if (a[0]==0)!=(b[0]==0): out.write('BACK %s %d %d\n'%(f,a[0],b[0]))
if cache: json.dump(C,open(cache,'w'))
print(dict(T));print('lost without going back',why.most_common(30));print(dict(S))
