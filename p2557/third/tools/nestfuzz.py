# Random functions with loops in loops, checked against a Python model of the
# same program. Usage: nestfuzz.py COMPILER SEED N [--run K] [BASE]
import random,subprocess,sys,tempfile,os,re
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
class Bad(Exception): pass
class Long(Exception): pass
class Ret(Exception):
    def __init__(s,v): s.v=v
class G:
    def __init__(s,seed):
        s.R=random.Random(seed); s.n=0; s.pk=[]; s.py=[]
    def name(s,p='v'): s.n+=1; return f'{p}{s.n}'
    def e(s,k,t,p): s.pk.append('    '*k+t); s.py.append('    '*k+p)
    def pick(s,sc): return s.R.choice(sc)
    def atom(s,sc):
        if sc and s.R.random()<.75:
            v=s.pick(sc); return v,v
        c=s.R.choice([0,1,2,3,4,5,7,16,200,255]); return f'u8({c})',str(c)
    def cond(s,sc):
        a=s.atom(sc) if s.R.random()<.2 else (s.pick(sc),)*2; b=s.atom(sc); op=s.R.choice(['<','<=','>','>=','==','!='])
        return f'{a[0]} {op} {b[0]}',f'{a[1]} {op} {b[1]}'
    def leave(s,k,loops):
        # a statement that leaves
        r=s.R.random()
        if loops and r<.6 :
            # break of the innermost loop with a value
            v=s.atom(loops[-1]['sc']); return f'break {v[0]};',f'{loops[-1]["r"]} = {v[1]}; break'
        v=s.atom(loops[-1]['sc'] if loops else s.top); return f'return {v[0]};',f'return {v[1]}'
    def guard(s,k,c,loops,sc):
        if s.inloan: return False
        if loops: loops[-1]['sc']=sc
        else: s.top=sc
        l=s.leave(k,loops); s.e(k,f'if ({c[0]}) {{ {l[0]} }} else {{ unit }};',f'if {c[1]}:'); s.py.append('    '*(k+1)+l[1]); return True
    def arith(s,k,sc,loops):
        x=s.pick(sc); y=s.atom(sc); op=s.R.choice(['+','-','*','/','%','+','-','+']); v=s.name()
        if s.R.random()<.8:
            if op=='+':
                if y[0].startswith('u8'): c=(f'{x} > u8({255-int(y[1])})',f'{x} > {255-int(y[1])}')
                else:
                    t=s.name(); s.e(k,f'let {t} = u8(255) - {y[0]};',f'{t} = 255 - {y[1]}'); c=(f'{x} > {t}',f'{x} > {t}')
            elif op=='-': c=(f'{x} < {y[0]}',f'{x} < {y[1]}')
            elif op=='*':
                y=(f'u8({s.R.choice([2,3])})',); y=(y[0],y[0][3:-1]); m=255//int(y[1]); c=(f'{x} > u8({m})',f'{x} > {m}')
            else: c=(f'{y[0]} == u8(0)',f'{y[1]} == 0')
            if s.R.random()<.06: c=tuple(z.replace('>','<').replace('==','!=') for z in c)
            if not s.guard(k,c,loops,sc):
                # inside a loan: a choice instead of leaving
                neg=tuple(z.replace('>','<=') if '>' in z else z.replace('<','>=') if '<' in z else z.replace('==','!=') for z in c)
                s.e(k,f'let {v} = if ({neg[0]}) {{ {x} {op} {y[0]} }} else {{ u8(1) }};',f'{v} = op("{op}",{x},{y[1]}) if {neg[1]} else 1'); return v
        s.e(k,f'let {v} = {x} {op} {y[0]};',f'{v} = op("{op}",{x},{y[1]})'); return v
    def stmts(s,k,sc,mut,loops,depth,count):
        sc=list(sc)
        for _ in range(count):
            r=s.R.random()
            if r<.33: sc.append(s.arith(k,sc,loops))
            elif r<.45 and mut:
                m=s.pick(mut); v=s.atom(sc); s.e(k,f'loan_write({m}) {{ |w| store(w, {v[0]}) }};',f'{m} = {v[1]}')
            elif r<.5 : 
                m=s.name('m'); v=s.atom(sc); s.e(k,f'let {m} = {v[0]};',f'{m} = {v[1]}'); mut=mut+[m]; sc.append(m)
            elif r<.62:
                i=s.pick(sc); j=s.name('i'); v=s.name()
                if s.R.random()<.92 and not s.inloan:
                    s.guard(k,(f'{i} >= u8(4)',f'{i} >= 4'),loops,sc)
                if s.R.random()<.5 or s.inloan:
                    s.e(k,f'let {v} = loan_read(arr) {{ |r| read(element(array_span(r), usize({i}))) }};',f'{v} = at(arr,{i})') if not s.inloan else s.e(k,f'let {v} = if ({i} < u8(4)) {{ read(element(s, usize({i}))) }} else {{ u8(0) }};',f'{v} = at(arr,{i}) if {i} < 4 else 0')
                    sc.append(v)
                else:
                    x=s.atom(sc); s.e(k,f'loan_write(arr) {{ |w| store(element(array_span(w), usize({i})), {x[0]}) }};',f'put(arr,{i},{x[1]})')
            elif r<.72 and depth<4:
                c=s.cond(sc); s.e(k,f'if ({c[0]}) {{',f'if {c[1]}:'); s.py.append('    '*(k+1)+'pass')
                s.stmts(k+1,sc,mut,loops,depth+1,s.R.randrange(1,3)); 
                s.pk.append('    '*k+'unit } else {'); s.py.append('    '*k+'else:'); s.py.append('    '*(k+1)+'pass')
                s.stmts(k+1,sc,mut,loops,depth+1,s.R.randrange(0,2)); s.pk.append('    '*k+'unit };')
            elif r<.9 and s.nl<4 and len(loops)<3: sc.append(s.loop(k,sc,mut,loops,depth))
            elif not s.inloan and s.nl<4 and len(loops)<3 and s.R.random()<.6:
                # a loop inside a loan of the array
                s.inloan=True; v=s.name()
                s.pk.append('    '*k+f'let {v} = loan_write(arr) {{ |wa| let s = array_span(wa);'); s.py.append('    '*k+'if True:')
                x=s.loop(k+1,[z for z in sc],mut,[],depth); s.pk.append('    '*k+f'{x} }};'); s.py.append('    '*k+f'{v} = {x}'); s.inloan=False; sc.append(v)
            else:
                c=s.cond(sc); s.guard(k,c,loops,sc)
        return sc
    def loop(s,k,sc,mut,loops,depth):
        s.nl+=1; r=s.name('r'); np=s.R.choice([1,1,2,2,3]); ps=[s.name('p') for _ in range(np)]
        init=[s.atom(sc) for _ in ps]
        if s.R.random()<.7: init[0]=('u8(0)','0')
        s.pk.append('    '*k+f'let {r} = loop ('+', '.join(f'{p} = {i[0]}' for p,i in zip(ps,init))+') {')
        s.py.append('    '*k+', '.join(ps)+' = '+', '.join(i[1] for i in init)); s.py.append('    '*k+'while True:'); s.py.append('    '*(k+1)+'tick()')
        own={'r':r,'sc':None}; inner=loops+[own]; isc=sc+ps
        old=s.inloan
        bound=s.atom(sc); bound=bound if s.R.random()<.4 else (lambda c:(f'u8({c})',str(c)))(s.R.choice([2,3,4,5,9]))
        op=s.R.choice(['>=','>=','>=','==','>'])
        own['sc']=isc
        b=s.atom(isc); s.e(k+1,f'if ({ps[0]} {op} {bound[0]}) {{ break {b[0]}; }} else {{ unit }};',f'if {ps[0]} {op} {bound[1]}:'); s.py.append('    '*(k+2)+f'{r} = {b[1]}; break')
        body=s.stmts(k+1,isc,mut,inner,depth+1,s.R.randrange(1,5))
        for _ in range(s.R.choice([1,1,2])):
            step=s.name(); 
            nxt=[]
            for i,p in enumerate(ps):
                if i==0 and s.R.random()<.9:
                    t=s.name(); s.e(k+1,f'let {t} = {p} + u8(1);',f'{t} = op("+",{p},1)'); nxt.append((t,t))
                else: nxt.append(s.atom(body) if s.R.random()<.8 else (p,p))
            if _==0 and s.R.random()<.3:
                c=s.cond(body); s.pk.append('    '*(k+1)+f'if ({c[0]}) {{ continue('+', '.join(x[0] for x in nxt)+'); } else { unit };')
                s.py.append('    '*(k+1)+f'if {c[1]}:'); s.py.append('    '*(k+2)+', '.join(ps)+' = '+', '.join(x[1] for x in nxt)+'; continue')
        s.pk.append('    '*(k+1)+'continue('+', '.join(x[0] for x in nxt)+');'); s.py.append('    '*(k+1)+', '.join(ps)+' = '+', '.join(x[1] for x in nxt))
        s.pk.append('    '*k+'};'); return r
    def make(s):
        s.nl=0; s.inloan=False
        sc=s.stmts(1,['a','b'],['m0'],[],0,s.R.randrange(1,3)); 
        x=s.loop(1,sc+['m0'],['m0'],[],0); sc=sc+[x,'m0']
        sc=s.stmts(1,sc,['m0'],[],0,s.R.randrange(0,3)); v=s.atom(sc); 
        pk='fn f(a: u8, b: u8) -> u8 {\n    let m0 = a;\n    let arr = Array<u8,4>{u8(1), u8(2), u8(3), a};\n'+'\n'.join(s.pk)+f'\n    {v[0]}\n}}\n'
        py='def f(a,b):\n    m0 = a\n    arr = [1,2,3,a]\n'+'\n'.join(s.py)+f'\n    return {v[1]}\n'
        return pk,py
def model(py):
    st=[0]
    def op(o,x,y):
        if o in '/%' and y==0: raise Bad(f'{x}{o}{y}')
        v={'+':x+y,'-':x-y,'*':x*y}[o] if o in '+-*' else (x//y if o=='/' else x%y)
        if not 0<=v<256: raise Bad(f'{x}{o}{y}')
        return v
    def at(a,i):
        if i>3: raise Bad(f'[{i}]')
        return a[i]
    def put(a,i,v): at(a,i); a[i]=v
    def tick():
        st[0]+=1
        if st[0]>3000: raise Long()
    g=dict(op=op,at=at,put=put,tick=tick); exec(py,g)
    def run(a,b): st[0]=0; return g['f'](a,b)
    return run
INPUTS=[(a,b) for a in (0,1,2,3,4,5,8,100,127,128,200,254,255) for b in (0,1,2,3,4,7,9,64,250,254,255)]
def one(j):
    exe,base,seed,run=j
    pk,py=G(seed).make(); r=model(py); bad=None; res=[]
    for a,b in INPUTS:
        try: res.append(((a,b),r(a,b)))
        except Long: pass
        except Bad as x: bad=(a,b,str(x)); break
    with tempfile.TemporaryDirectory() as d:
        f=d+'/p.nl'; good=res[:: max(1,len(res)//12)] if res else []
        m='fn main() -> unit {\n'+''.join(f'    let z{i} = f(u8({x[0]}), u8({x[1]})); assert(z{i} == u8({v}));\n' for i,(x,v) in enumerate(good))+'}\n'
        open(f,'w').write(pk)
        try: p=subprocess.run([exe,'--check',f],capture_output=True,text=True,timeout=60)
        except subprocess.TimeoutExpired: return seed,'TIMEOUT',bad,'',pk
        code=(re.search(r'\[([A-Z0-9-]+)\]',p.stderr+p.stdout) or [None,'?'])[1]
        k='acc' if p.returncode==0 else 'ref' if p.returncode in (1,3) else 'CRASH'
        if base:
            q=subprocess.run([base,'--check',f],capture_output=True,text=True); 
            if q.returncode==0 and k!='acc': k='LOST'
        if k=='acc' and bad: return seed,'UNSOUND',bad,'',pk
        if k=='acc' and run and seed%run==0 and good:
            open(f,'w').write(pk+m); c=d+'/p.c'; p=subprocess.run([exe,'--emit-c17-to',c,f],capture_output=True,text=True)
            if p.returncode: return seed,'NOC',None,(p.stderr or p.stdout)[:200],pk+m
            q=subprocess.run(['gcc-14','-std=c17','-w','-O1','-fsanitize=address,undefined','-fno-sanitize-recover=all',c,'-o',d+'/x'],capture_output=True,text=True)
            if q.returncode: return seed,'CC',None,q.stderr[:300],pk+m
            q=subprocess.run([d+'/x'],capture_output=True,text=True,timeout=60)
            if q.returncode: return seed,'RUN',None,q.stderr[:300],pk+m
            return seed,'ran',bad,'',''
        return seed,k,bad,code if k!='acc' else '',pk
if __name__=='__main__':
    av=sys.argv[1:]; run=0
    if '--run' in av: i=av.index('--run'); run=int(av[i+1]); del av[i:i+2]
    exe,s,n=av[0],int(av[1]),int(av[2]); base=av[3] if len(av)>3 else None
    C=Counter(); D=Counter(); shown=Counter()
    with ProcessPoolExecutor(4) as ex:
        for seed,k,bad,code,pk in ex.map(one,[(exe,base,i,run) for i in range(s,s+n)],chunksize=4):
            C[k,'bad' if bad else 'good']+=1
            if code and not bad: D[code]+=1
            if k in('UNSOUND','CRASH','TIMEOUT','NOC','CC','RUN','LOST'):
                shown[k]+=1
                if shown[k]<=2: print(k,seed,bad,code); print(pk)
    print(dict(C)); print(D.most_common(12))
