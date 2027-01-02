#!/usr/bin/env python3
"""chosenptr.py NEW [OLD...] -- loan_read_ptr through a `ptr` that was chosen among variables of the same function (row 34, P02 of the independent R, #2596).
Axes: how it is chosen x what is written between the choice and the read x what is relied on x the numbers in the variables (known, or from the caller). A model runs every program for c = 0, 1: wrong where the index into a table of 5 can be too big, or where a variable that is gone is read."""
import collections,itertools,os,re,subprocess,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
TAB='{ let t = Array<u8,5>{u8(10), u8(11), u8(12), u8(13), u8(14)}; loan_read(t) { |z| read(element(array_span(z), usize(%s))) } }'
P=lambda v:f'let p{v} = loan_read({v}) {{ |r| ptr_from_ref(r) }}; '
HOW={'if':'let p = if (c) { px } else { py }; ','match':'let o = if (c) { Option<u8>::Some(u8(1)) } else { Option<u8>::None }; let p = match o { Some(k) => { px }, None => { py }, }; ','twice':'let p0 = if (c) { px } else { pw }; let p = if (c) { p0 } else { py }; ',
 'loop':'let p = loop (i = u8(0), z = py) { if (i < n) { continue(i + u8(1), px); } else { break z; } }; ','made in the arms':'let p = if (c) { loan_read(x) { |r| ptr_from_ref(r) } } else { loan_read(y) { |r| ptr_from_ref(r) } }; ',
 'an option':'let o = if (c) { Option<ptr<u8>>::Some(px) } else { Option<ptr<u8>>::None }; let p = match o { Some(k) => { k }, None => { py }, }; ','gone':'let p = if (c) { px } else { let v = u8(1); loan_read(v) { |r| ptr_from_ref(r) } }; '}
W=lambda v,k:f'loan_write({v}) {{ |r| store(r, u8({k})) }}; '
ACT={'nothing':[],'x small':[('x',2)],'x big':[('x',9)],'y big':[('y',9)],'both small':[('x',0),('y',3)],'x big in an arm':[('x',9,'c')],'y big in an arm':[('y',9,'c')],'w big':[('w',9)],'x big, then small':[('x',9),('x',3)]}
RD='loan_read_ptr(p) { |r| read(r) }'
REL={'p':f'let v = {RD}; {TAB%"v"}','p, asked':f'let v = {RD}; if (v < u8(5)) {{ {TAB%"v"} }} else {{ u8(1) }}','x after p is asked':f'let v = {RD}; if (v < u8(5)) {{ {TAB%"x"} }} else {{ u8(1) }}','p after x is asked':f'if (x < u8(5)) {{ let v = {RD}; {TAB%"v"} }} else {{ u8(1) }}',
 'p after both are asked':f'if (x < u8(5)) {{ if (y < u8(5)) {{ let v = {RD}; {TAB%"v"} }} else {{ u8(1) }} }} else {{ u8(1) }}','p plus 2':f'let v = {RD}; {TAB%"{ v + u8(2) }"}','read before the writes':None,'written while it is lent':None}
def programs():
    for h,a,r,start in itertools.product(HOW,ACT,REL,((1,2),(1,3),('a','b'))):
        s=lambda k:f'u8({k})' if isinstance(k,int) else k
        b=f'let x = {s(start[0])}; let y = {s(start[1])}; let w = u8(4); let n = if (c) {{ u8(1) }} else {{ u8(0) }}; '+P('x')+P('y')+P('w')+HOW[h]
        wr=''.join((f'if (c) {{ {W(o[0],o[1])}unit }} else {{ unit }}; ' if len(o)>2 else W(*o)) for o in ACT[a])
        if r=='read before the writes': b+=f'let v = {RD}; '+wr+TAB%'v'
        elif r=='written while it is lent':
            if not ACT[a]: continue
            b+=f'let v = loan_read_ptr(p) {{ |r| let k = read(r); {wr}read(r) }}; '+TAB%'v'
        else: b+=wr+REL[r]
        out=[]
        for c in(1,0):
            V=[(1,1),(8,8)] if start[0]=='a' else [start]
            for x,y in V:
                m={'x':x,'y':y,'w':4}; tgt='x' if c else 'y'
                if h=='gone' and not c: out.append('a variable that is gone'); continue
                before=m[tgt]
                for o in ACT[a]:
                    if len(o)<3 or c: m[o[0]]=o[1]
                v=before if r=='read before the writes' else m[tgt]; I={'p':v,'p plus 2':v+2,'read before the writes':v,'written while it is lent':v}.get(r)
                if r=='p, asked': I=v if v<5 else None
                elif r=='x after p is asked': I=m['x'] if v<5 else None
                elif r=='p after x is asked': I=v if m['x']<5 else None
                elif r=='p after both are asked': I=v if m['x']<5 and m['y']<5 else None
                out.append(1 if I is None else 10+I if I<5 else 'out of range')
        bad=next((o for o in out if isinstance(o,str)),None)
        g='work(u8(1), u8(1), c)' if start[0]=='a' else 'work(c)'; g2='work(u8(8), u8(8), c)' if start[0]=='a' else None
        t='fn work('+('a: u8, b: u8, ' if start[0]=='a' else '')+f'c: bool) -> u8 {{ {b} }}\nexport(c) fn go(c: bool, big: bool) -> u8 {{ '+(f'if (big) {{ {g2} }} else {{ {g} }}' if g2 else g)+' }\n'
        yield f'{h}/{a}/{r}/{start[0]}{start[1]}',t,bad,out
MAIN='#include <stdio.h>\n#include "l.h"\nint main(void){for(int c=1;c>=0;c--)for(int b=0;b<%d;b++)printf("%%d ",(int)go(c,b));return 0;}\n'
def one(x):
    n,t,bad,want=x
    with tempfile.TemporaryDirectory() as d:
        open(d+'/a.nl','w').write(t); o=[]
        for v in V: q=subprocess.run([v,'--check',d+'/a.nl'],capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',q.stderr); o.append('ok' if q.returncode==0 else m[1] if m else f'EXIT {q.returncode}')
        ran=''
        if o[0]=='ok' and not bad:
            open(d+'/m.c','w').write(MAIN%(len(want)//2)); q=subprocess.run(f'{V[0]} --emit-c-library l a.nl && gcc -std=gnu17 -w -fsanitize=address,undefined -fsanitize-address-use-after-scope -fno-sanitize-recover=all m.c l.c -o m && ./m',shell=True,cwd=d,capture_output=True,text=True); ran='ran' if q.stdout.split()==[str(w) for w in want] else f'DIFFERS {q.stdout} {want} {q.stderr[:150]}'
    return n,bad,o,ran
if __name__=='__main__':
    X=[*programs()]
    if sys.argv[1]=='show': print(next(x[1] for x in X if x[0]==sys.argv[2])); sys.exit()
    V=[os.path.abspath(v) for v in sys.argv[1:]]; X=list(ThreadPoolExecutor(4).map(one,X)); print('programs',len(X),collections.Counter(x[1] or 'right' for x in X))
    for i,v in enumerate(V):
        b=[x[0] for x in X if x[1] and x[2][i]=='ok']; print(os.path.basename(v),'right accepted',dict(collections.Counter(x[0].split('/')[0] for x in X if not x[1] and x[2][i]=='ok')),'| WRONG ACCEPTED',len(b),b[:6])
        for s in(0,1): print('   ','wrong' if s else 'right','refused',collections.Counter((x[0].split('/')[0 if not s else 2],x[2][i]) for x in X if bool(x[1])==s and x[2][i]!='ok').most_common(12))
        if i: print('    LOST',[x[0] for x in X if not x[1] and x[2][i]=='ok' and x[2][0]!='ok'][:5])
    print('run',collections.Counter(x[3] for x in X).most_common(5))
