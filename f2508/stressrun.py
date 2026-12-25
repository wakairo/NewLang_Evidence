# 関数の呼出しのたびに世界を必ず複製して入れ替える版（path_call の最後に nl_sem_clone と nl_sem_commit を足す。ASanつき）で、既存の .nl を全部流して比べる。pathは作業環境のもの。
import subprocess,sys,glob,os,re,collections,time
from concurrent.futures import ThreadPoolExecutor
F=sorted(subprocess.run("git -C /tmp/r2 ls-files '*.nl'",shell=True,capture_output=True,text=True).stdout.split()); env=dict(os.environ,ASAN_OPTIONS='detect_leaks=0'); t0=time.time()
def one(f):
    if time.time()-t0>400: return None
    r=[]
    for k in ('/tmp/b1p/newlangc','/tmp/st/b/newlangc'):
        try: q=subprocess.run([k,'--check','/tmp/r2/'+f],capture_output=True,text=True,env=env,timeout=60)
        except subprocess.TimeoutExpired: r.append(('TIME','')); continue
        m=re.search(r'\[([A-Z0-9-]+)\]',q.stderr); s=re.search(r'SUMMARY.*|runtime error.*',q.stderr); r.append((q.returncode,s.group(0) if s else m.group(1) if m else ''))
    return f,r
with ThreadPoolExecutor(4) as ex: R=[x for x in ex.map(one,F) if x]
print(len(F),len(R)); D=[x for x in R if x[1][0]!=x[1][1]]; print(len(D)); c=collections.defaultdict(list)
for f,r in D: c[(r[0],r[1])].append(f)
for k,v in sorted(c.items(),key=lambda x:-len(x[1]))[:25]: print(len(v),k,v[:2])
