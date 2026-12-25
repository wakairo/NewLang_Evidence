import json,subprocess,sys,resource,time
Z=[json.loads(l) for l in open('/tmp/t12/archive/cycle12-loops/shapes-public.jsonl')]
def cpu(c,s):
    a=resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime; r=subprocess.run([c,'--check','/dev/stdin'],input=s,text=True,capture_output=True).returncode
    return resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime-a,r
R=[(cpu(sys.argv[2],z['source']),cpu(sys.argv[1],z['source']),z['id']) for z in Z]
for w in(0,3):
    t=sorted((x for x in R if x[0][1]==w),reverse=True); print('rc',w,len(t),'new total %.1f main total %.1f'%(sum(x[0][0] for x in t),sum(x[1][0] for x in t)),t[:3])
