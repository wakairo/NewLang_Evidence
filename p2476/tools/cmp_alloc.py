import subprocess,sys,tempfile,re,os
old,new,*fs=sys.argv[1:]
T='/home/user/base/tests/p2429/trace.c'
for f in fs:
    with tempfile.TemporaryDirectory() as d:
        n=0;base={}
        for k,b in (('o',old),('n',new)):
            c=subprocess.run([b,f],capture_output=True,text=True); assert not c.returncode,(f,k)
            open(f'{d}/{k}.c','w').write(c.stdout)
            for h in ('gcc-14','clang-23'):
                for lv in ('-O0','-O2'):
                    e=f'{d}/{k}{h}{lv}'
                    q=subprocess.run([h,'-std=c17','-Wall','-Wextra','-Wpedantic','-Werror',lv,'-fno-builtin-malloc','-fno-builtin-free',f'{d}/{k}.c',T,'-Wl,--wrap=malloc,--wrap=free','-o',e],capture_output=True,text=True); assert not q.returncode,q.stderr
                    fail=0
                    while True:
                        p=subprocess.run([e],capture_output=True,text=True,env=dict(os.environ,P2429_FAIL=str(fail),P2429_LATER='0')); assert not p.returncode
                        assert sorted(re.findall(r'A(\d+)',p.stdout))==sorted(re.findall(r'F(\d+)',p.stdout)),p.stdout
                        if k=='o': base[h,lv,fail]=p.stdout
                        else: assert base[h,lv,fail]==p.stdout,(f,fail,p.stdout,base[h,lv,fail]); n+=1
                        if fail==0: reqs=len(re.findall(r'A\d+',p.stdout))
                        fail+=1
                        if fail>reqs: break
        print('OK',f,n,'pairs equal:',' | '.join(base['gcc-14','-O0',i] for i in range(reqs+1)))
