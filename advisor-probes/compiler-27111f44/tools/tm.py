import json,subprocess,time
from concurrent.futures import ThreadPoolExecutor
ix=dict(l.rstrip('\n').split('\t') for l in open('in.idx'))
H=[r['h'] for r in map(json.loads,open('reg.jsonl')) if r['v']=='new' and r['rc']==3 and 'r-originals' in ix[r['h']]]
def one(h):
    o=[]
    for a in ([],['--errors=some']):
        t=time.time(); p=subprocess.run(['/home/user/b-new/newlangc',*a,'--check',f'in/{h}.nl'],capture_output=True,text=True,errors='replace',timeout=60); o+= [time.time()-t,sum(l.startswith('note:') for l in p.stderr.split('\n')[:3])>0]
    return o
with ThreadPoolExecutor(3) as ex: R=list(ex.map(one,H))
print(len(R),'default',round(sum(r[0] for r in R),1),'s advice',sum(r[1] for r in R),'| some',round(sum(r[2] for r in R),1),'s advice',sum(r[3] for r in R),'max',max(r[2] for r in R))
