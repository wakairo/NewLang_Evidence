import json,os,re,collections,subprocess,glob,sys
from multiprocessing import Pool
V={'FF':{},'old00':dict(NL_SUM='00',NL_SPANALL='1'),'old11':dict(NL_SUM='11'),'sp11':dict(NL_SUM='11',NL_SPANALL='1'),'mix':dict(NL_SUM='21',NL_SPANALL='1',NL_LOG='1'),'none':dict(NL_SUM='21',NL_SPANALL='1',NL_BODY='none'),'one':dict(NL_SUM='21',NL_SPANALL='1',NL_BODY='one')}
def one(z):
    g,n,i,s=z;p=f'/dev/shm/cv{os.getpid()}.nl';open(p,'w').write(s);r=dict(g=g,n=n,i=i)
    for k,e in V.items():
        if k!='FF' and (k in('old00','old11') and g=='set' or r['FF'][0]!=0 and k!='mix' or k=='one' and r['none'][0]==0):
            r[k]=r['none'] if k=='one' and 'none' in r else [9,'-'];continue
        try:a=subprocess.run(['/tmp/m/sS','--check',p],capture_output=True,text=True,env=dict(os.environ,**e),timeout=200)
        except subprocess.TimeoutExpired: r[k]=['T','TIME'];continue
        m=re.search(r'error\(\w+\)\[([^\]]*)\]',a.stderr);r[k]=[a.returncode,m.group(1) if m else '']
        if k=='mix':
            C=[x.split() for x in a.stderr.split('\n') if x.startswith('CALL ') and x.split()[1]!='main']
            B=[x for x in a.stderr.split('\n') if x.startswith('BODY ') and x.split()[1]!='main']
            r['calls']=len(C);r['bodies']=len(B);r['why']=dict(collections.Counter(x[2] for x in C))
            S=collections.defaultdict(set)
            for x in C:S[x[4]].add(x[2])
            r['sites']=len(S);r['sumsites']=sum(v=={'summary'} for v in S.values())
    return r
if __name__=='__main__':
    Z=[]
    for f in sorted(glob.glob('/tmp/m/sets/*.jsonl')):
        for i,l in enumerate(open(f)):
            d=json.loads(l)
            if 'source' in d:Z.append(('set',os.path.basename(f)[:-6],i,d['source']))
    def add(g,paths):
        for f in subprocess.run(['find']+paths+['-name','*.nl'],capture_output=True,text=True).stdout.split(): Z.append((g,f,0,open(f,errors='replace').read()))
    if len(sys.argv)>2: Z=[]
    add('tests',['/tmp/m/sum/tests']);add('plain',['/tmp/m/ord','/tmp/m/t18/archive','/tmp/m/t17/archive'])
    with Pool(4) as p,open(sys.argv[1],'w') as o:
        for r in p.imap_unordered(one,Z,8):o.write(json.dumps(r)+'\n')
