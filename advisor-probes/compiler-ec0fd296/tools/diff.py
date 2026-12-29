import re,random,subprocess,sys,time,collections,os
from concurrent.futures import ThreadPoolExecutor
seed,secs=int(sys.argv[1]),float(sys.argv[2]); rnd=random.Random(seed); D=f'mut{seed}'; os.makedirs(D,exist_ok=True)
pre=open('adv/pre.txt').read()
X='advisor-probes/compiler-fb131b48/exchange/'
B={'grow3':open(X+'grow_3.nl').read()}
for n in os.listdir('adv'):
    if n.endswith('.nl'): B[n]=open('adv/'+n).read()
B['push']=B['grow3'].replace('put3(p, x);','put3(p, x);')
def mut(s):
    L=s.split('\n')
    for _ in range(rnd.choice((1,1,2,3))):
        c=rnd.random()
        if c<.25:
            T=list(re.finditer(r'usize\(\d+\)',s))
            if T: m=rnd.choice(T); s=s[:m.start()]+f'usize({rnd.choice((0,1,2,5,7,8,9,64))})'+s[m.end():]
        elif c<.45:
            T=list(re.finditer(r'<=|>=|==|(?<= )[<>](?= )',s))
            if T: m=rnd.choice(T); s=s[:m.start()]+rnd.choice(['<','<=','>','>=','=='])+s[m.end():]
        elif c<.75: # move or repeat one statement
            T=[m for m in re.finditer(r'(?:let \w+ = [^;{}]*;|store\([^;{}]*\);)',s)]
            if len(T)>1:
                m,k=rnd.sample(T,2); 
                s=s[:k.start()]+m[0]+' '+s[k.start():] if rnd.random()<.5 else (s[:m.start()]+s[m.end():])
        else:
            T=[m for m in re.finditer(r'\b(?:n|s|ok|p|q|w|used|room|at|i|a|b|c|x|grow|outer|wipe|push)\b(?!:)',s)]
            m=rnd.choice(T); s=s[:m.start()]+rnd.choice(T)[0]+s[m.end():]
    return s
def one(a):
    i,s=a; f=f'{D}/{i}.nl'; open(f,'w').write(s); R=[]
    for v in('new','proto','always'):
        try:
            p=subprocess.run([f'/tmp/b_{v}/newlangc','--check',f],capture_output=True,text=True,timeout=20); m=re.search(r'error[^\[\n]*\[([A-Z0-9-]+)',p.stderr); R.append((p.returncode,m and m[1]))
        except subprocess.TimeoutExpired: R.append(('TO',None))
    if len(set(r[0] for r in R))==1 and R[0][0]!=0: os.remove(f)
    return i,R
C=collections.Counter(); t=time.time(); i=0
with ThreadPoolExecutor(2) as ex:
    while time.time()-t<secs:
        A=[]
        for _ in range(100): A.append((i,mut(rnd.choice(list(B.values()))))); i+=1
        for j,R in ex.map(one,A):
            k=tuple(r[0] for r in R); C[k]+=1
            if len(set(k))>1 and C[k]<8: print(f'{D}/{j}.nl',R)
print(i,dict(C))
