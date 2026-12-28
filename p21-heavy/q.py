import sys,subprocess,os
for f in sys.argv[1:]:
    print('==',f); U={'R':set(),'F':set()}; last=''; nq=0
    r=subprocess.run(['/tmp/p21/ib/newlangc','--check',f],capture_output=True,text=True,env={**os.environ,'ZZQ':'1'})
    for l in r.stderr.splitlines():
        if l[:2]=='Q ':
            w=l.split(); U[w[1]]|=set(w[5:]); last=set(w[5:]); nq+=1
            if w[1]=='F': lastF=set(w[5:])
        elif l[:2]=='D ':
            if ' answers' in l and 'ok=0' in l: print(l[:140],'\n   questions',nq,'last',sorted(last),'\n   R',sorted(U['R']),'\n   F',sorted(U['F']))
            U={'R':set(),'F':set()}; last='';nq=0
