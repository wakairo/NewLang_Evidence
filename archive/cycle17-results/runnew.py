import json,subprocess,os,sys,collections,tempfile
from multiprocessing.pool import ThreadPool
B,J=sys.argv[1:3]
D=[d for d in json.load(open(J)) if d[0]=='newly accepted']
env=dict(os.environ,PATH='/tmp/w/bin14:'+os.environ['PATH'])
def one(d):
    t=tempfile.mkdtemp(dir='/tmp/s17'); s=d[5]; s=s if isinstance(s,str) else s.decode()
    open(t+'/a.nl','w').write(s)
    q=subprocess.run([B,t+'/a.nl'],capture_output=True)
    if q.returncode: r='no C %d %s'%(q.returncode,q.stderr[:90])
    else:
        open(t+'/a.c','wb').write(q.stdout)
        q=subprocess.run(['gcc','-std=c17','-w','-fsanitize=address,undefined','-fno-sanitize-recover=all',t+'/a.c','-o',t+'/a'],capture_output=True,env=env)
        if q.returncode: r='cc fails '+q.stderr[:200].decode()
        else:
            try: q=subprocess.run([t+'/a'],capture_output=True,timeout=20); r='exit %d %s'%(q.returncode,q.stderr[:100])
            except subprocess.TimeoutExpired: r='timeout'
    subprocess.run(['rm','-rf',t]); return (d[3],r)
for k,n in collections.Counter(ThreadPool(4).map(one,D)).items(): print(n,k)
