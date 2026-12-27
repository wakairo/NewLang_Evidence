"""sumset.py OUT SETS... : verdict of every public program with the body (FF) and with summaries (11, 01, 10, 00)."""
import subprocess,sys,json,os,re,collections,tempfile
from multiprocessing import Pool
L=['FF','11','01','10','00']
def run(path,level,one='',log=False):
    e=dict(os.environ,NL_SUM=level,NL_ONE=one)
    if log:e['NL_LOG']='1'
    try:a=subprocess.run(['/tmp/m/sS','--check',path],capture_output=True,text=True,env=e,timeout=120)
    except subprocess.TimeoutExpired:return 'time','',''
    m=re.search(r'error\((\w+)\)\[([^\]]*)\]',a.stderr)
    return a.returncode,m.group(2) if m else '',a.stderr
OLD={(r['set'],r['i']):r for r in map(json.loads,open('/tmp/m/sumset.jsonl'))} if os.path.exists('/tmp/m/sumset.jsonl') else {}
def one(z):
    name,i,src=z
    p=f'/dev/shm/sum{os.getpid()}.nl';open(p,'w').write(src)
    r={'set':name,'i':i,'FF':OLD[name,i]['FF'],'calls':OLD[name,i]['calls']}
    for l in L[1:]:
        rc,code,err=run(p,l)
        r[l]=[rc,code]
        if l=='FF':
            rc2,_,err=run(p,l,log=True)
            r['calls']=collections.Counter(' '.join(x.split()[2:3]) for x in err.splitlines() if x.startswith('CALL'))
    return r
if __name__=='__main__':
    Z=[]
    for f in sys.argv[2:]:
        for i,line in enumerate(open(f)):
            d=json.loads(line)
            if 'source' in d:Z.append((os.path.basename(f)[:-6],i,d['source']))
    with Pool(4) as p,open(sys.argv[1],'w') as o:
        for r in p.imap_unordered(one,Z,8):o.write(json.dumps(r)+'\n')
