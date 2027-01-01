import random,subprocess,sys,collections
from concurrent.futures import ThreadPoolExecutor
N,seed,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
def gen(s):
    R=random.Random(s); k=R.randint(2,7); names=[f'x{i}' for i in range(k)]; par=['p','q','r']
    boolc=R.random()<.25
    init=[R.choices(par,(4,3,2))[0] for _ in names]
    cnt=[0]
    def stm(d):
        z=R.random()
        if z<.62 or d>2:
            a=R.randrange(k); b=names[(a+1)%k] if R.random()<.6 else R.choice(names+par)
            return [('set',names[a],b)]
        if z<.74: return [('use',R.choice(names+par),R.choice(names+par))]
        if z<.9: return [('if',R.choice(['i == u8(%d)'%R.randint(0,5),'f','%s <= %s'%(R.choice(names),R.choice(names+par))]),sum((stm(d+1) for _ in range(R.randint(1,3))),[]),[] if R.random()<.5 else stm(d+1))]
        return [('loop',R.randint(1,3),sum((stm(d+1) for _ in range(R.randint(1,3))),[]))]
    if R.random()<.55: B=[('set',names[i],names[i+1]) for i in range(k-1)]; B.insert(R.randint(0,len(B)),('use',names[0],R.choice(par)))
    else: B=[]
    B+=sum((stm(0) for _ in range(R.randint(1,4))),[])
    if R.random()<.5: R.shuffle(B)
    tail=[('use',R.choice(names),R.choice(names+par))]
    # guard: a use (a,b) means b-a is asked
    def src(B,lv):
        o=''
        for x in B:
            cnt[0]+=1; c=cnt[0]
            if x[0]=='set': o+=f'let t{c} = {x[2]}; loan_write({x[1]}) {{ |w| store(w, t{c}) }}; '
            elif x[0]=='use': o+=f'let w{c} = {x[2]} - {x[1]}; '
            elif x[0]=='if': o+=f'if ({x[1].replace("i ==",lv+" ==")}) {{ {src(x[2],lv)}unit }} else {{ {src(x[3],lv)}unit }}; '
            else:
                v=f'j{c}'; o+=f'loop ({v} = u8(0)) {{ if ({v} >= u8({x[1]})) {{ break unit; }} else {{ unit }}; {src(x[2],v)}continue({v} + u8(1)); }}; '
        return o
    t='fn main() -> unit { unit }\nexport(c) fn go(p: u8, q: u8, r: u8, f: bool) -> u8 { if (p <= q) { unit } else { return u8(0); }; if (q <= r) { unit } else { return u8(0); };\n'+''.join(f'let {a} = {b}; ' for a,b in zip(names,init))+f'\nloop (i = u8(0)) {{ if (i >= u8(9)) {{ break unit; }} else {{ unit }}; {src(B,"i")}continue(i + u8(1)); }}; {src(tail,"u8(0)")}\nu8(0) }}\n'
    def run(inp):
        E=dict(zip(par,inp[:3])); E.update({a:E[b] for a,b in zip(names,init)}); f=inp[3]
        def ex(B,i):
            for x in B:
                if x[0]=='set': E[x[1]]=E[x[2]]
                elif x[0]=='use':
                    if E[x[2]]<E[x[1]]: return True
                elif x[0]=='if':
                    c=x[1]; v=f if c=='f' else (i==int(c[8:-1]) if c.startswith('i ==') else E[c.split(' <= ')[0]]<=E[c.split(' <= ')[1]])
                    if ex(x[2] if v else x[3],i): return True
                else:
                    for j in range(x[1]):
                        if ex(x[2],j): return True
            return False
        for i in range(9):
            if ex(B,i): return True
        return ex(tail,0)
    bad=any(run(x) for x in((1,2,3,True),(1,2,3,False),(1,1,2,False),(1,2,2,True),(0,5,9,True)))
    return t,bad
def one(s):
    t,bad=gen(s); f=f'/tmp/sp/r70-{s%64}-{s}.nl'; open(f,'w').write(t)
    r=subprocess.run([N,'--check',f],capture_output=True,text=True); import os
    code='ok' if not r.returncode else (r.stderr.split('[')+['?]'])[1].split(']')[0]
    if not(bad and code=='ok'): os.unlink(f)
    return s,bad,code
with ThreadPoolExecutor(4) as x: O=list(x.map(one,range(seed,seed+n)))
C=collections.Counter((b,c) for _,b,c in O); print(C.most_common(12)); print('WRONG',[s for s,b,c in O if b and c=='ok'][:10])
