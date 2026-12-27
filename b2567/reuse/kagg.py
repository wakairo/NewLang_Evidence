import json,subprocess,os,glob,sys
from concurrent.futures import ThreadPoolExecutor
fs=sorted(glob.glob(sys.argv[1]))
def r(f):
    o='/tmp/w/out/k'+os.path.basename(f)
    try: subprocess.run(['/tmp/w/bk/newlangc','--check',f],capture_output=True,timeout=200,env=dict(os.environ,NLB_OUT=o,NLK='1')); j=json.load(open(o)); os.unlink(o); return f,j
    except Exception as e: return f,{}
with ThreadPoolExecutor(4) as e: J=list(e.map(r,fs))
print('files',len(J),'none',sum(not j for _,j in J))
print('calls',sum(j.get('kcalls',0) for _,j in J),'need',sum(j.get('kneed',0) for _,j in J))
n='full facts path content borrow owner assumed alias'.split()
for i in range(8): print(n[i],'hit',sum(j['khit'][i] for _,j in J if j),'bad',sum(j['kbad'][i] for _,j in J if j),'files',sum(j['kbad'][i]>0 for _,j in J if j))
json.dump(J,open('/tmp/w/kagg.json','w'))
B=[f for f,j in J if j and j['kbad'][0]]; print(B[:8])
