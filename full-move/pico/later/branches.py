"""branches.py (run it here): the ten branches of p2.nl made asserts, after each change. None may stop."""
import re,subprocess,sys
src=open('../causes.py').read()
ns={}; exec(src[src.index('B = {'):src.index('def sh(')],ns); B=ns['B']
for i in (1,2,3,8):
    s=open(f'{i}/p2/p2.nl').read(); miss=[]
    for n,(a,b,c) in B.items():
        if s.count(a)==1: s=s.replace(a,b)
        else: miss.append(n)
    subprocess.run(f'rm -rf b/{i}; mkdir -p b/{i}; cp -r {i}/c0 {i}/p2 {i}/test.c b/{i}',shell=True); open(f'b/{i}/p2/p2.nl','w').write(s)
    r=subprocess.run(['./step.sh',*sys.argv[1:3],f'b/{i}'],capture_output=True,text=True,env={'COUNT':'100000','PATH':'/usr/bin:/bin:/usr/local/bin'})
    print(i,'missing',miss,'exit',r.returncode,'check runs same:',len(re.findall(r'^check.*four exit 0',r.stdout,re.M)),flush=True)
