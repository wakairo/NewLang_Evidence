"""measure.py COMPILER OUTDIR [names...] : run the frozen originals through one compiler, one at a time."""
import subprocess as S,sys,os,re,json,time
D=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));C,O=sys.argv[1:3];os.makedirs(O,exist_ok=True)
X=json.load(open(D+'/expected.json'));T=1800
def timed(cmd,tag):
    rf=f'{O}/{tag}.time';t=time.time()
    try:
        p=S.run(['/usr/bin/time','-v','-o',rf]+cmd,stdout=S.PIPE,stderr=S.STDOUT,timeout=T);rc=p.returncode;out=p.stdout
    except S.TimeoutExpired as e: rc='timeout';out=e.stdout or b''
    dt=time.time()-t;open(f'{O}/{tag}.out','wb').write(out)
    m=re.search(r'Maximum resident set size \(kbytes\): (\d+)',open(rf).read()) if os.path.exists(rf) else None
    sig=os.path.exists(rf) and 'terminated by signal' in open(rf).read()
    return dict(rc='signal' if sig else rc,s=round(dt,3),mb=round(int(m[1])/1024,1) if m else None,out=out.decode('utf8','replace'))
W=['-Wl,--wrap=malloc,--wrap=calloc,--wrap=realloc,--wrap=aligned_alloc,--wrap=free']
def run(exe):
    try: p=S.run([exe],capture_output=True,timeout=300,text=True)
    except S.TimeoutExpired: return dict(rc='timeout')
    m=re.search(r'ALLOC=(\d+) FREE=(\d+)',p.stderr);return dict(rc=p.returncode,alloc=m and int(m[1]),free=m and int(m[2]),err=p.stderr[-600:])
res={}
for n,x in X.items():
    if sys.argv[3:] and n not in sys.argv[3:]: continue
    f=f"{D}/{x['file']}";r=res[n]=dict(kind=x['kind'],check=timed([C,'--check',f],n+'.check'));c=f'{O}/{n}.c'
    if os.path.exists(c): os.remove(c)
    if r['check']['rc']==0:
        r['emit']=timed([C,'--emit-c17-to',c,f],n+'.emit')
        if r['emit']['rc']==0:
            for tag,cc in (('gcc',['gcc-14','-O2']),('clang',['clang','-O2']),('san_gcc',['gcc-14','-O1','-g','-fsanitize=address,undefined','-fno-sanitize-recover=all']),('san_clang',['clang','-O1','-g','-fsanitize=address,undefined','-fno-sanitize-recover=all'])):
                exe=f'{O}/{n}.{tag}';w=[] if 'san' in tag else W+[D+'/tools/count_alloc.c']
                p=S.run(cc+['-std=c17',c]+w+['-o',exe],capture_output=True,text=True)
                r[tag]=dict(build=p.returncode,berr=p.stderr[-400:]);
                if p.returncode==0: r[tag].update(run(exe));os.remove(exe)
    if x['kind']!='bad':
        g=lambda t:r.get(t,{});
        r['pass']=r['check']['rc']==0 and all(g(t).get('build')==0 and g(t).get('rc')==0 for t in('gcc','clang','san_gcc','san_clang')) and all(g(t).get('alloc')==x['alloc'] and g(t).get('free')==x['free'] for t in('gcc','clang'))
    json.dump(res,open(O+'/results.json','w'),indent=1,ensure_ascii=False)
