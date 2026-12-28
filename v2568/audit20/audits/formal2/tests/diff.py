import random,struct,subprocess,sys,os
def model(x,b,cap,mode,lim):
    if x=='E' and mode: cap=min(cap,lim)
    d={}; i=0; last=None; M=2**32-1
    while i<len(b):
        k=chr(b[i])
        if x=='C' and k=='B':
            if len(b)-i<2: return 1,b''
            t=b[i+1:i+2]; d[t]=d.get(t,0)+1; i+=2; continue
        if len(b)-i<3: return 1,b''
        z=b[i+1]*256+b[i+2]; i+=3; m=1
        if x=='A' and k=='P':
            if i>=len(b): return 1,b''
            m=b[i]+1; i+=1
        if i+z>len(b): return 1,b''
        t=b[i:i+z]; i+=z
        if x=='B':
            if k=='R':
                if not last: return 1,b''
                k,t=last
            else: last=(k,t)
        if k=='A' or (x=='A' and k=='P'): d[t]=min(M,d.get(t,0)+m)
        elif k=='D': d.pop(t,None)
        elif x=='D' and k=='X':
            if t in d: d[t]=min(M,d[t]*2)
        else: return 1,b''
    if x=='H' and not d: return 4,b''
    o=b''
    for t,c in d.items():
        r=struct.pack('>HI',len(t),c)
        if x=='G':
            if len(o)>65535: return 2,b''
            r+=struct.pack('>H',len(o))
        o+=r+t
        if len(o)>cap: return 2,b''
    return 0,o
rnd=random.Random(5)
xs={'A':'ADP','B':'ADR','C':'ADB','D':'ADX','E':'AD','F':'AD','G':'AD','H':'AD'}
def gen(x):
    b=b''; few=rnd.random()<.3
    for _ in range(rnd.choice([0,1,2,5,12,40,200 if x=='D' else 60])):
        k=rnd.choice(xs[x]+(xs[x][-1]*3 if len(xs[x])>2 else 'A')) if rnd.random()<.995 else chr(rnd.randrange(128))
        t=bytes(rnd.choice(b'ab') for _ in range(rnd.choice([0,1] if few else [0,1,2,3])))
        if x=='G' and rnd.random()<.03: t=bytes([rnd.randrange(3)])*rnd.choice([65535,40000,65527,65528,65529])
        if x=='C' and k=='B': b+=b'B'+bytes([rnd.choice(b'ab')]); continue
        b+=k.encode()+struct.pack('>H',len(t))+(bytes([rnd.choice([0,1,255])]) if x=='A' and k=='P' else b'')+t
    if rnd.random()<.15 and b: b=b[:rnd.randrange(len(b))]
    return b
root='/home/user/aud/formal2/'
for x in sys.argv[2]:
    subprocess.run(['gcc-14','-O1','-g','-fsanitize=address,undefined','-D'+x,'-I'+root+sys.argv[1]+x,root+'tmp/drv.c','-o',root+'tmp/drv'],check=True)
    cs=[]
    for _ in range(1500 if x=='G' else 6000):
        b=gen(x); full=len(model(x,b,1<<40,0,0)[1]) or (1<<20 if len(b)>65535 else 0); near=lambda: max(0,full+rnd.choice([-1,0,0,1,50,-full]))
        cs.append((b,near(),rnd.randrange(3),near()))
    p=subprocess.run([root+'tmp/drv'],input=b''.join(struct.pack('<4I',len(b),c,m,l)+b for b,c,m,l in cs),capture_output=True)
    o=p.stdout; bad=0; j=0; codes={}
    for c in cs:
        if j+8>len(o): break
        a,u=struct.unpack_from('<2I',o,j); got=(a,o[j+8:j+8+u]); j+=8+u; w=model(x,*c); codes[a]=codes.get(a,0)+1
        if got!=w:
            bad+=1
            if bad<2: print('  first',c[0][:60],c[1:],'got',got[0],got[1][:60],'want',w[0],w[1][:60])
    print(x,'bad',bad,'of',len(cs),codes,'exit',p.returncode,[l for l in p.stderr.decode().split('\n') if 'ERROR' in l or 'runtime' in l][:2],flush=True)
