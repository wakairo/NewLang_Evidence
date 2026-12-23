import json,subprocess,os,re,concurrent.futures as cf,time,sys
b='/tmp/h2/hl'; L=json.loads(subprocess.check_output(['ctest','--test-dir',b,'--show-only=json-v1']))['tests']; T=time.time(); LIM=float(sys.argv[1]); os.makedirs('/tmp/h2/rl',exist_ok=True)
def go(a):
    i,x=a; d=f'/tmp/h2/rl/{i}'; 
    if os.path.exists(d+'/done') or 'command' not in x: return
    os.makedirs(d,exist_ok=True); e=dict(os.environ,CHFLOG=d); wd=b
    for p in x.get('properties',[]):
        if p['name']=='ENVIRONMENT': e.update(v.split('=',1) for v in p['value'])
        if p['name']=='WORKING_DIRECTORY': wd=p['value']
    if time.time()-T>540: return
    p=subprocess.Popen(x['command'],env=e,cwd=wd,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True)
    try: p.wait(LIM)
    except subprocess.TimeoutExpired: os.killpg(p.pid,9); open(d+'/cut','w'); p.wait()
    open(d+'/done','w')
with cf.ThreadPoolExecutor(4) as X: list(X.map(go,enumerate(L)))
done=sum(os.path.exists(f'/tmp/h2/rl/{i}/done') for i in range(len(L))); print('done',done,'of',len(L),'cut',sum(os.path.exists(f'/tmp/h2/rl/{i}/cut') for i in range(len(L))))
r={}
for n in(11,12,28,31,32,33,38,39,43): r[n]=[x['name'] for i,x in enumerate(L) if os.path.exists(f'/tmp/h2/rl/{i}/{n}')]; print(n,len(r[n]),r[n][:4])
json.dump(r,open('/tmp/h2/reach.json','w'))
