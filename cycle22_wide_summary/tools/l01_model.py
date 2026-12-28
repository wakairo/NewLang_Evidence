"""L01 (day's stock report): 3,000 random inputs, the expected answer by an own model, the C under ASan and UBSan."""
import random,re,struct,subprocess,sys
M64=2**64-1
def whole(t):
    if not t: return 'N'
    v=0
    for c in t:
        if not 48<=c<=57: return 'N'
        if v>100000000: return 'L'
        v=v*10+c-48
    return v
def price(t):
    if b'.' not in t:
        v=whole(t); return v if isinstance(v,str) else v*100 if v<=10**7 else 'L'
    d=t.index(b'.')
    if len(t)-d!=3: return 'N'
    a,b=whole(t[:d]),whole(t[d+1:])
    if isinstance(a,str): return a
    if isinstance(b,str): return b
    return a*100+b if a<=10**7 else 'L'
ERR={'N':3,'L':4}
def day(text):
    items={};rej=[]
    lines=text.split(b'\n')
    if lines[-1]==b'': lines.pop()
    for n,l in enumerate(lines,1):
        w=[x for x in re.split(rb'[ \t\r]+',l) if x]
        if not w or w[0][:1]==b'#': continue
        def go():
            cmd=w[0]
            if cmd not in(b'IN',b'OUT',b'BACK',b'COUNT',b'PRICE',b'LIMIT'): return 1
            if len(w)<2: return 2
            if not re.fullmatch(rb'[A-Z0-9]{1,8}',w[1]): return 5
            i=2;q=p=0
            if cmd!=b'PRICE':
                if len(w)<=i: return 2
                q=whole(w[i]);i+=1
                if isinstance(q,str): return ERR[q]
            if cmd in(b'IN',b'PRICE'):
                if len(w)<=i: return 2
                p=price(w[i]);i+=1
                if isinstance(p,str): return ERR[p]
            if len(w)>i: return 9
            it=items.get(w[1])
            if it is None:
                if cmd!=b'IN': return 6
                items[w[1]]=[q,p,0,q,0]; return 0
            if cmd==b'IN': it[1]=p
            if cmd in(b'IN',b'BACK'):
                if q>2**32-1-it[0]: return 10
                it[0]+=q;it[3]=min(M64,it[3]+q)
            elif cmd==b'OUT':
                if q>it[0]: return 7
                it[0]-=q;it[4]+=q
            elif cmd==b'COUNT': it[0]=q
            elif cmd==b'PRICE': it[1]=p
            else: it[2]=q
            return 0
        r=go()
        if r: rej.append((n,r))
    c=lambda v:b'%d.%02d'%(v//100,v%100)
    s=sorted(items.items(),key=lambda k:k[0].ljust(8,b'\0'))
    o=b''.join(k.ljust(8)+b' '+(b'%d'%v[0]).rjust(6)+b' '+c(v[1]).rjust(9)+b' '+c(v[0]*v[1]).rjust(12)+b'\n' for k,v in s)
    o+=b'TOTAL '+c(min(M64,sum(v[0]*v[1] for _,v in s)))+b'\nMOVED %d %d\n'%(sum(v[3] for _,v in s),sum(v[4] for _,v in s))
    o+=b''.join(b'LOW '+k+b' %d %d\n'%(v[0],v[2]) for k,v in s if v[0]<v[2])
    o+=b''.join(b'LINE %d REASON %d\n'%x for x in rej)
    return o,rej
H=r'''
#include "L01.h"
#include <stdio.h>
#include <stdlib.h>
int main(void){uint32_t h[2];while(fread(h,4,2,stdin)==2){uint8_t*t=malloc(h[0]?h[0]:1),*o=malloc(h[1]?h[1]:1);if(fread(t,1,h[0],stdin)!=h[0])return 9;
int32_t n=close_day(t,h[0],o,h[1]);fwrite(&n,4,1,stdout);if(n>0)fwrite(o,1,(size_t)n,stdout);
for(int r=0;r<12;r++){uint32_t k=(uint32_t)count_rejects(t,h[0],(uint8_t)r);fwrite(&k,4,1,stdout);}free(t);free(o);}return 0;}'''
open('h.c','w').write(H)
subprocess.run(['gcc-14','-std=c17','-O1','-fsanitize=address,undefined','-fno-sanitize-recover=all','L01.c','h.c','-o','h'],check=True)
R=random.Random(int(sys.argv[1]))
def line():
    W=[b'IN',b'OUT',b'BACK',b'COUNT',b'PRICE',b'LIMIT']; r=R.random()
    if r<.05: return R.choice([b'',b'# x',b'  \t',b'#IN A 1 1',b'STOP A 1',b'in A 1 1',b'IN',b'OUT a 1',b'IN ABCDEFGHI 1 1'])
    c=R.choice(W+[b'IN']*3); code=R.choice([b'A',b'AB',b'B7',b'ZZZZZZZZ',b'0',b'ABCDEFGH',b'A0'])
    q=R.choice([b'%d'%R.randrange(200)]*6+[b'4294967295',b'1000000009',b'999999999',b'1x',b'-1',b'0007'])
    p=R.choice([b'%d.%02d'%(R.randrange(500),R.randrange(100))]*5+[b'7',b'10000000',b'10000001.00',b'1.5',b'1.234',b'.50',b'a.10',b'9999999.99'])
    a=[c,code]+([q] if c!=b'PRICE' else [])+([p] if c in(b'IN',b'PRICE') else [])
    if R.random()<.04: a.append(b'more')
    if R.random()<.04: a.pop()
    return R.choice([b' ',b'\t',b'  '] if R.random()<.2 else [b' ']).join(a)+R.choice([b'',b'',b'\r'])
T=[b'',b'\n',b'IN A 5 1.00\nOUT A 2\nLIMIT A 9']+[b'\n'.join(line() for _ in range(R.choice([1,3,10,40,120])))+R.choice([b'',b'\n']) for _ in range(1000)]
E=[];I=b''
for t in T:
    o,rej=day(t); cap=R.choice([len(o),100000,len(o)-1,0])
    I+=struct.pack('II',len(t),cap)+t
    E+=[(struct.pack('i',len(o))+o if cap>=len(o) else struct.pack('i',-2))+b''.join(struct.pack('I',sum(r==k for _,r in rej)) for k in range(12))]
r=subprocess.run(['./h'],input=I,capture_output=True)
print('exit',r.returncode,r.stderr[:300],len(T),'inputs','all equal' if r.stdout==b''.join(E) else 'DIFFERENT')
if r.stdout!=b''.join(E):
    p=0
    for t,e in zip(T,E):
        if r.stdout[p:p+len(e)]!=e: print(t[:300],'\n',e[:400],'\n',r.stdout[p:p+len(e)][:400]);break
        p+=len(e)
