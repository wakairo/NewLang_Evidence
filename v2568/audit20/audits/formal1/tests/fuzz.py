import random,struct,subprocess,sys
def model(x,d,cap,lim):
    if x=='C' and lim>=0: cap=min(cap,lim)
    s={};i=0;n=len(d);last=None
    while i<n:
        k=chr(d[i]);times=1
        if x=='A' and k=='B':
            if n-i<2:return 1,0,b''
            t=d[i+1:i+2];i+=2;k='A'
        else:
            if n-i<3:return 1,0,b''
            z=d[i+1]*256+d[i+2];j=i+3
            if x=='F' and k=='P':
                if j>=n:return 1,0,b''
                times=d[j]+1;j+=1
            if j+z>n:return 1,0,b''
            t=d[j:j+z];i=j+z
            if x=='F' and k=='P':k='A'
            if x=='B':
                if k=='R':
                    if last is None:return 1,0,b''
                    k,t=last
                else:last=k,t
        if k=='A':s[t]=s.get(t,0)+times
        elif k=='D':s.pop(t,None)
        elif x=='G' and k=='X':
            if t in s:s[t]*=2
        else:return 1,0,b''
    if x=='D' and not s:return 4,0,b''
    o=b''
    for t,c in s.items():
        if x=='E' and len(o)>65535:return 2,0,b''
        h=struct.pack('>HI',len(t),min(c,2**32-1))
        if x=='E':h+=struct.pack('>H',len(o))
        o+=h+t
    return (2,0,b'') if len(o)>cap else (0,len(o),o)
def gen(x,r):
    kinds={'A':'AAABBBD','B':'AADRRR','F':'APPD','G':'AXXXD'}.get(x,'AAD')
    if x=='G' and r.random()<.2: kinds='AXXXXXXXXXXXXXXXXXXXXX'
    d=b'';al=r.choice([1,2,40]);mx=r.choice([0,1,1,3])
    if x=='E' and r.random()<.03: mx=60000
    for _ in range(r.choice([0,1,2,3,5,10,40,60])):
        k=r.choice(kinds);z=r.randint(0,mx)
        t=(bytes(r.randrange(al) for _ in range(2))+bytes(z))[:z] if z>9 else bytes(r.randrange(al) for _ in range(z))
        if x=='A' and k=='B':d+=b'B'+bytes([r.randrange(al)]);continue
        d+=k.encode()+struct.pack('>H',z)+(bytes([r.choice([0,1,255])]) if k=='P' else b'')+t
    q=r.random()
    if q<.15:d=d[:r.randint(0,len(d))]
    elif q<.25 and d:
        p=r.randrange(len(d));d=d[:p]+bytes([r.randrange(256)])+d[p+1:]
    return d
x,exe,N=sys.argv[1],sys.argv[2],int(sys.argv[3]);r=random.Random(7);cs=[]
for _ in range(N):
    d=gen(x,r);full=len(model(x,d,10**9,-1)[2]);cap=max(0,r.choice([full,full,full+5,full-1,r.randint(0,full+1)]))
    lim=r.choice([-1,-2,0,full,full-1 if full else 0,10**6]) if x=='C' else -1
    cs.append((d,cap,lim))
p=subprocess.run([exe],input=b''.join(struct.pack('<IIq',len(d),c,l)+d for d,c,l in cs),capture_output=True)
L=p.stdout.decode().split('\n')[:-1];bad=0
from collections import Counter;cnt=Counter()
for i,(d,c,l) in enumerate(cs):
    e=model(x,d,c,l);w='%d %d %s'%(e[0],e[1],e[2].hex());cnt[e[0]]+=1
    g=L[i] if i<len(L) else 'NO ANSWER'
    if g!=w:
        bad+=1;print('BAD',i,d[:60].hex(),'n',len(d),'cap',c,'lim',l,'got',g[:60],'want',w[:60])
        if bad>2 or g=='NO ANSWER':break
print(x,exe,'cases',N,'bad',bad,'rc',p.returncode,dict(cnt));print('\n'.join(p.stderr.decode().split('\n')[:4]))
