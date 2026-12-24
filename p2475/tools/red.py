# delta reducer on statements: red.py FILE CODE [emit]
import sys,re,subprocess,time
f,code=sys.argv[1:3]; N='/home/user/w/b1/newlangc'; emit=len(sys.argv)>3; t0=time.time()
def bad(s):
    q=subprocess.run([N]+([] if emit else ['--check'])+['/dev/stdin'],input=s.encode(),capture_output=True); return code.encode() in q.stderr
s=open(f).read(); assert bad(s)
def toks(s): return re.findall(r'[^;{}]*[;{}]|[^;{}]+$',s)
t=toks(s); n=len(t)//2
while n>=1 and time.time()-t0<50:
    i=0; ch=False
    while i<len(t) and time.time()-t0<50:
        seg=t[i:i+n]; j=''.join(seg)
        if j.count('{')==j.count('}'):
            c=t[:i]+t[i+n:]
            if bad(''.join(c)): t=c; ch=True; continue
        i+=1
    if not ch or n>1: n=n//2 if not ch else n
print(''.join(t))
