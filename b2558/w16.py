import json,re,subprocess,os,sys,tempfile
from multiprocessing import Pool
sys.path.insert(0,'/tmp/w'); from proxy import proxy
H=2.3179e9;q=lambda v,p:sorted(v)[min(len(v)-1,int(p*len(v)))]
r=[json.loads(l) for l in open('/tmp/w/all.jsonl')]
own=[x['src'] for x in r if x['set']=='cycle14-sets' and x['ok'] and 'HeapArray' in x['src'] and re.search(r'^sum ',x['src'],re.M)]
def nomain(s): return s.split('fn main(')[0]+'fn main() -> unit { unit }\n' if 'fn main(' in s else s
def go(a):
    s,w=a;o=tempfile.mktemp(dir='/tmp/w/t')
    c=subprocess.run(['/tmp/w/cb/newlangc','--check','/dev/stdin'],input=s,capture_output=True,text=True,env={**os.environ,'NLM':'1','NLM_OUT':o,'NLW':str(w)});d=json.loads(open(o).read());os.remove(o);return c.returncode,d,c.stderr
os.makedirs('/tmp/w/t',exist_ok=True)
base=None
with Pool(4) as p:
  for name,f,w in (('as it is',str,0),('Copy struct instead of HeapArray',proxy,0),('empty main',nomain,0),('seal: no function bodies',str,1),('seal: also no names, types, functions',str,2),('seal: nothing of a world',str,3)):
    R=p.map(go,[(f(s),w) for s in own],4);ok=[d for c,d,e in R if c==0];g=lambda k:q([k(x) for x in ok],.5)
    base=base or [(c,e) for c,d,e in R]
    print(name,'accepted',len(ok),'of',len(R),'ms med %.1f p95 %.1f max %.0f'%tuple(1e3*q([x['total'] for x in ok],z)/H for z in(.5,.95,1)),'bodies',g(lambda x:x['bodies']),'sealed worlds',g(lambda x:x['states_sealed']),'sealMB %.1f cmpMB %.1f cloneMB %.1f'%tuple(g(lambda x,k=k:x[k]/1e6) for k in('seal_bytes','compare_bytes','clone_bytes')),'syntaxMB %.1f worldMB %.1f nodeMB %.1f'%tuple(g(lambda x,k=k:x[k]/1e6) for k in('syntax_bytes','world_bytes','node_bytes')),'share seal %.0f clone %.0f'%tuple(100*g(lambda x,k=k:x[k]/x['total']) for k in('seal_ticks','clone_ticks')),'changed',sum(a!=(c,e) for a,(c,d,e) in zip(base,R)) if f is str else '')
