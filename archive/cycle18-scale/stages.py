"""stages.py NEWLANGC NAME FILE... [--count COUNTING_COMPILER] : where a program stops, with the time and the memory of each stage, one at a time.
definitions: --check of the text without export(c) and nonnull, so nothing is entered from C.
entry: --check of the text as it is.  C: --emit-c-library, which checks again and writes the C.
COUNTING_COMPILER is the same version with p18-size/count.patch and --coverage: bodies that were checked, different keys among them
(function, facts that reach it from the arguments), and copies of the world."""
import sys,os,re,subprocess,resource,time,tempfile,threading,pathlib,shutil,json,statistics
GB=12; STOP=180; H=pathlib.Path(__file__).resolve().parent.parent/'cycle17-scale/port/8/phr_out.h'  # the C header of web and twice
def run(cmd,env=None,out=None):
    f=tempfile.TemporaryFile(); t=time.time()
    p=subprocess.Popen(cmd,stdout=subprocess.DEVNULL,stderr=out or f,env={**os.environ,**(env or {})},preexec_fn=lambda:resource.setrlimit(resource.RLIMIT_AS,(GB<<30,)*2))
    k=threading.Timer(STOP,p.kill); k.start(); _,st,ru=os.wait4(p.pid,0); k.cancel(); p.returncode=os.waitstatus_to_exitcode(st); t=time.time()-t
    f.seek(0); e=f.read(4000000).decode(errors='replace'); m=re.search(r'error\(\w+\)\[([A-Z0-9-]+)\]',e)
    return ('ok' if p.returncode==0 else m[1] if m else f'stopped {p.returncode}'),t,ru.ru_maxrss/1024
def med(cmd,n):
    r=[run(cmd) for _ in range(n)]; return r[0][0],statistics.median(x[1] for x in r),max(x[2] for x in r)
def count(cov,f):
    b=pathlib.Path(cov).resolve().parent
    for g in b.rglob('*.gcda'): g.unlink()
    with tempfile.TemporaryFile() as o:
        s=run([cov,'--check',str(f)],{'XK':'1'},o); o.seek(0); n=0; keys=set(); fn={}
        for l in o:
            if l.startswith(b'K> '): _,d,name,h=l.split()[:4]; n+=1; keys.add((name,h)); fn[name]=fn.get(name,0)+1
    clones=0
    for g in b.rglob('*.gcda'):
        q=subprocess.run(['gcov-14','-t','-j',str(g)],capture_output=True).stdout
        for line in q.splitlines():
            for x in json.loads(line)['files']:
                for u in x['functions']:
                    if u['name']=='nl_sem_clone': clones=max(clones,u['execution_count'])
    top=sorted(fn.items(),key=lambda x:-x[1])[:3]
    return n,len(keys),clones,' '.join(f'{a.decode()}:{c}' for a,c in top)
def main():
    a=sys.argv[1:]; cov=None
    if '--count' in a: i=a.index('--count'); cov=a[i+1]; del a[i:i+2]
    comp,name,files=a[0],a[1],a[2:]; print(f'| {name} | lines | functions | definitions | entry | C | bodies checked | different keys | copies of the world | most checked |\n|---|---|---|---|---|---|---|---|---|---|',flush=True)
    for f in map(pathlib.Path,files):
        t=f.read_text(); d=pathlib.Path(tempfile.mkdtemp()); (d/'x.nl').write_text(re.sub(r'\bnonnull (\w+:)',r'\1',t.replace('export(c) ',''))); row=[]
        x=med([comp,'--check',str(d/'x.nl')],1); n=3 if x[1]<3 else 1
        for c in ([comp,'--check',str(d/'x.nl')],[comp,'--check',str(f)],[comp,'--emit-c-library',str(d/'o'),str(f)]+(['--c-header',str(H)] if 'extern(c, struct' in t else [])):
            r=med(c,n); row.append(f'{r[0]}, {r[1]:.2f} s, {r[2]:.0f} MB')
        k=count(cov,f) if cov else ('','','','')
        print('|',f.stem,'|',len(t.splitlines()),'|',len(re.findall(r'(?m)^(?:export\(c\) )?fn ',t)),'|',' | '.join(row),'|',' | '.join(map(str,k)),'|',flush=True); shutil.rmtree(d)
main()
