import subprocess,sys,tempfile,os
old,new,*fs=sys.argv[1:]
def x(a,**k): return subprocess.run(a,capture_output=True,text=True,timeout=60,**k)
for f in fs:
    with tempfile.TemporaryDirectory() as d:
        r={}
        for k,b in (('1',old),('2',new)):
            c=x([b,f]); assert not c.returncode; open(f'{d}/{k}.c','w').write(c.stdout)
            for h in ('gcc-14','clang-23'):
                for lv in ('-O0','-O2'):
                    e=f'{d}/{k}{h}{lv}'; q=x([h,'-std=c17','-w',lv,f'-DSOME={k}','-fno-builtin-malloc','-fno-builtin-free',f'{d}/{k}.c','/tmp/dump.c','-Wl,--wrap=malloc,--wrap=free','-o',e]); assert not q.returncode,q.stderr
                    for fail in range(0,6): 
                        p=x([e],env=dict(os.environ,P2429_FAIL=str(fail))); assert not p.returncode; r.setdefault((h,lv,fail),[]).append(p.stdout)
        bad=[k for k,v in r.items() if v[0]!=v[1]]
        print('OK' if not bad else 'DIFF',f,len(r),'pairs'); 
        if bad: print(bad[0],*r[bad[0]],sep='\n')
