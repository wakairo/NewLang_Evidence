"""The eleven examples, read the old way and the ordinary way: do they take and release the same allocations in the same order?"""
import subprocess,os
T='/home/user/p2476/tests/p2199/fixtures/'
for n in 'R0-false R0-true R1-else-false R1-else-true R1-then-false R1-then-true N2-raw-false N2-raw-true N2-typed-false N2-typed-true SHAPE-rebind'.split():
    o=[]
    for b in('/tmp/oldnl','/tmp/w/rd/nl'):
        p=subprocess.run([b,T+n+'.nl'],capture_output=True,text=True);assert p.returncode==0,p.stderr
        open('/tmp/w/e.c','w').write(p.stdout)
        subprocess.run(['gcc-14','-std=c17','-w','-O0','-fsanitize=address,undefined','-fno-builtin','e.c','tr.o','-Wl,--wrap=malloc,--wrap=free','-o','e'],check=True)
        o.append([(q.returncode,q.stdout.split(),q.stderr) for f,l in((0,0),(1,0),(1,1),(2,0),(2,1)) for q in[subprocess.run(['./e'],capture_output=True,text=True,env=dict(os.environ,P2429_FAIL=str(f),P2429_LATER=str(l)))]])
    print(n,'same' if o[0]==o[1] else o,o[0][0][1])
