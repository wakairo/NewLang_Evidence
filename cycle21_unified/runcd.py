import sys,subprocess,os,re,collections,concurrent.futures as cf,tempfile
T=[]; D={d:set(open(d+'/dif').read().split(chr(10))) for d in sys.argv[1:]}
for d in sys.argv[1:]:
    for l in open(d+'/res'):
        s=l.rstrip('\n').split('\t')
        if s[5] not in D[d]: continue
        if s[2]=='0'==s[3]:
            a,b=[open(f'{d}/{s[4]}.{x}.c').read() for x in 'ot']
            if a!=b and 'int main(void)' in a and 'int main(void)' in b: T.append((d,s[4],s[5]))
def run(p):
    with tempfile.TemporaryDirectory(dir='/dev/shm') as t:
        c=subprocess.run(['gcc-14','-std=c17','-O1','-w','-fsanitize=address,undefined','-fno-sanitize-recover=all',p,'-o',t+'/m'],capture_output=True)
        if c.returncode: return ('cc',c.stderr[:200])
        try: q=subprocess.run([t+'/m'],capture_output=True,timeout=30)
        except subprocess.TimeoutExpired: return 'time'
        return q.returncode,q.stdout,re.sub(rb'0x\w+|==\d+==|\S+\.c:\d+|\(BuildId.*|/dev/shm\S*',b'',q.stderr)[:120]
def one(t):
    d,k,f=t; return f,run(f'{d}/{k}.o.c'),run(f'{d}/{k}.t.c')
C=collections.Counter(); n=0
with cf.ThreadPoolExecutor(4) as e:
    for f,a,b in e.map(one,T):
        C[(a==b,str(a[0]))]+=1
        if a!=b: print(f,a,b)
print(len(T),C)
