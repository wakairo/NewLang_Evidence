import subprocess,random,re,sys,os
from multiprocessing import Pool
W='/home/user/w/wt_a/'; pool=open('pool.txt').read().split()
T=re.compile(rb'\w+|\s+|//[^\n]*|.',re.S)
X=[b'(',b')',b'{',b'}',b'[',b']',b';',b',',b'=',b'!',b'==',b'let',b'if',b'else',b"'x'",b'"s"',b'/*',b'*/',b'.',b'as usize',b'0x1f',b'1',b'fn',b'const N: u8 = 1;',b'enum',b'while',b'mut',b'None',b'return',b'&',b'::',b'<',b'\xc3\xa9',b'\0',b'\'',b'match',b'|',b'nonnull']
def g(seed):
    r=random.Random(seed); t=T.findall(open(W+r.choice(pool),'rb').read())
    for _ in range(r.randint(1,5)):
        i=r.randrange(len(t)); k=r.random()
        if k<.3: del t[i]
        elif k<.6: t.insert(i,r.choice(X))
        elif k<.8: t[i]=r.choice(X)
        else: t[i]=t[r.randrange(len(t))]
    if r.random()<.1: t=t[:r.randrange(len(t))]
    f=f'/tmp/fz_{os.getpid()}.nl'; b=b''.join(t); open(f,'wb').write(b)
    try: p=subprocess.run(['ba/newlangc','--errors=some','--check',f],capture_output=True,timeout=60)
    except subprocess.TimeoutExpired: open(f'/tmp/fzbad_{seed}.nl','wb').write(b); return seed,'timeout'
    if p.returncode not in(0,3) or b'Sanitizer' in p.stderr or b'runtime error' in p.stderr:
        open(f'/tmp/fzbad_{seed}.nl','wb').write(b); return seed,p.returncode,p.stderr[-600:].decode(errors='replace')
if __name__=='__main__':
    with Pool(4) as P: R=P.map(g,range(int(sys.argv[1]),int(sys.argv[2])),16)
    B=[x for x in R if x]; print(len(R),'bad',len(B)); [print(x) for x in B[:3]]
