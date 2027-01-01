# usage: cw.py LIST OUT NEW OLD  (env for NEW: TW WW ST)
import sys,os,subprocess,concurrent.futures as cf,hashlib,time
lst,out,new,old=sys.argv[1:]
files=[l.strip() for l in open(lst)]
os.makedirs(out,exist_ok=True)
def run(b,f,k,lib):
    L=f'/tmp/cwt/{k}'; t=time.time()
    args=[b,'--emit-c-library',L,f] if lib else [b,f]
    with open(L+'.o','wb') as o, open(L+'.e','wb') as e:
        p=subprocess.Popen(args,stdout=o,stderr=e)
        while True:
            pid,st,ru=os.wait4(p.pid,os.WNOHANG)
            if pid: break
            if time.time()-t>100: p.kill(); os.waitpid(p.pid,0); p.returncode=0; return 'T','',[],b'',100,0
            time.sleep(0.001 if time.time()-t<.2 else .05)
        p.returncode=os.waitstatus_to_exitcode(st)
    c=open(L+'.o','rb').read()
    if lib and os.path.exists(L+'.c'): c+=open(L+'.c','rb').read(); os.unlink(L+'.c')
    e=open(L+'.e',errors='replace').read().splitlines()
    os.unlink(L+'.o');os.unlink(L+'.e')
    s=[l for l in e if l.startswith('ST ')]
    return p.returncode,'\n'.join(l for l in e if not l.startswith('ST ')),s,c,ru.ru_utime+ru.ru_stime,ru.ru_maxrss//1024
os.makedirs('/tmp/cwt',exist_ok=True)
def one(f):
    lib=b'export(c)' in open(f,'rb').read()
    k=hashlib.md5((f+out).encode()).hexdigest()[:14]
    a=run(new,f,k+'n',lib); b=run(old,f,k+'o',lib)
    same='same' if a[:2]==b[:2] else 'RC' if a[0]!=b[0] else 'DIAG'
    cd=a[3]!=b[3]
    if cd or same!='same':
        open(f'{out}/{k}.n.c','wb').write(a[3]); open(f'{out}/{k}.o.c','wb').write(b[3])
    tr=[l[3:] for l in a[2] if 'telling=1' in l and ('passes=0' in l or 'search=1' in l)]
    return '\t'.join(map(str,[same,'C' if cd else '-',a[0],b[0],f'{a[4]:.3f}',f'{b[4]:.3f}',a[5],b[5],k,f,' ; '.join(tr)]))
with cf.ThreadPoolExecutor(int(os.environ.get('J','4'))) as ex, open(out+'/res','w') as r:
    for l in ex.map(one,files): r.write(l+'\n')
