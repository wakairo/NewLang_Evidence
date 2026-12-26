import json,os,resource,subprocess,sys,tempfile
from multiprocessing import Pool
MODE=sys.argv[1]
def one(z):
    o=tempfile.mktemp(dir='/tmp/w/t'); a=resource.getrusage(resource.RUSAGE_CHILDREN)
    q=subprocess.run(['/tmp/w/cb/newlangc','--check','/dev/stdin'],input=z[2],capture_output=True,text=True,env=dict(os.environ,NLM=MODE,NLM_OUT=o))
    b=resource.getrusage(resource.RUSAGE_CHILDREN)
    d=json.loads(open(o).read()); os.remove(o)
    d.update(set=z[0].split('/')[-2],id=z[1],ok=q.returncode==0,code=(q.stderr.split('[')+[''])[1].split(']')[0] if '[' in q.stderr else '',t=b.ru_utime-a.ru_utime,size=len(z[2]),err=q.stderr)
    return d
if __name__=='__main__':
    os.makedirs('/tmp/w/t',exist_ok=True); Z=[]
    for f in sys.argv[3:]:
        for i,z in enumerate(map(json.loads,open(f))):
            if 'source' in z: Z.append((f,str(z.get('id',i))[:12]+f'#{i}',z['source']))
    with Pool(4) as p,open(sys.argv[2],'w') as o:
        for d in p.imap(one,Z,4): o.write(json.dumps(d)+'\n')
