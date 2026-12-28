"""Random number functions, whose summaries are compared with what an interpreter returns.

usage: relfuzz.py NEWLANGC FIRST_SEED COUNT"""
import json,random,subprocess,sys,os,collections
from concurrent.futures import ThreadPoolExecutor
NC,S,N=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
class Ret(Exception):
    def __init__(s,v): s.v=v
def gen(R,fns,name):
    opt=R.random()<.3; P=['a','b','c'][:R.randint(1,3)]; cnt=[0]
    def atom(E): return ('v',R.choice(E)) if R.random()<.8 else ('n',R.choice([0,1,2,3,7,10,100]))
    def ex(E,d=0):
        k=R.random()
        if d>2 or k<.45: return atom(E)
        if k<.55: return ('/',ex(E,d+1),R.randint(1,5))
        if k<.65: return ('%',ex(E,d+1),R.randint(1,9))
        if k<.85: return ('if',cond(E),ex(E,d+1),ex(E,d+1))
        u=[f for f in fns if not f['opt']]
        if k<.95 and u:
            f=R.choice(u); return ('call',f,[atom(E) for _ in f['P']])
        x,y=atom(E),atom(E); return ('ifsub',x,y,ex(E,d+1))
    def cond(E): return (R.choice(['<','<=','==','!=','>']),atom(E),atom(E))
    def ret(E): return ('none',) if opt and R.random()<.3 else (('some',ex(E)) if opt else ex(E))
    def body(E,d):
        E=list(E); out=[]
        for _ in range(R.randint(0,3)):
            k=R.random()
            if k<.4: cnt[0]+=1; v='v%d'%cnt[0]; out.append(('let',v,ex(E))); E.append(v)
            elif k<.85: out.append(('ret',cond(E),ret(E)))
            elif k<.95 and d<2: out.append(('if2',cond(E),body(E,d+1),R.random()<.5))
            else: out.append(('loop',atom(E),ret([*E,'i%d'%(cnt[0]+1)]),'i%d'%(cnt[0]+1),cond([*E,'i%d'%(cnt[0]+1)]))); cnt[0]+=1
        return (out,ret(E))
    f=dict(name=name,P=P,opt=opt); f['body']=body(P,0); return f
def te(e):
    k=e[0]
    if k=='v': return e[1]
    if k=='n': return 'usize(%d)'%e[1]
    if k in'/%' : return '{ %s %s usize(%d) }'%('{ '+te(e[1])+' }',k,e[2])
    if k=='if': return '{ if (%s) { %s } else { %s } }'%(tc(e[1]),te(e[2]),te(e[3]))
    if k=='ifsub': return '{ if (%s <= %s) { %s - %s } else { %s } }'%(te(e[1]),te(e[2]),te(e[2]),te(e[1]),te(e[3]))
    if k=='call': return '%s(%s)'%(e[1]['name'],', '.join(map(te,e[2])))
    if k=='none': return 'Option<usize>::None'
    if k=='some': return 'Option<usize>::Some(%s)'%te(e[1])
def tc(c): return '%s %s %s'%(te(c[1]),c[0],te(c[2]))
def tb(b):
    s=''
    for x in b[0]:
        if x[0]=='let': s+='let %s = %s; '%(x[1],te(x[2]))
        elif x[0]=='ret': s+='if (%s) { return %s; } else { unit }; '%(tc(x[1]),te(x[2]))
        elif x[0]=='if2': s+='if (%s) { %s } else { unit }; '%(tc(x[1]),tb((x[2][0],None))+('return %s;'%te(x[2][1]) if x[3] else 'unit'))
        else: s+='loop (%s = usize(0)) { if (%s < %s) { if (%s) { return %s; } else { unit }; continue(%s + usize(1)); } else { break unit; } }; '%(x[3],x[3],te(x[1]),tc(x[4]),te(x[2]),x[3])
    return s+(te(b[1]) if b[1] else '')
def ev(e,E):
    k=e[0]
    if k=='v': return E[e[1]]
    if k=='n': return e[1]
    if k=='/': return ev(e[1],E)//e[2]
    if k=='%': return ev(e[1],E)%e[2]
    if k=='if': return ev(e[2] if ec(e[1],E) else e[3],E)
    if k=='ifsub': x,y=ev(e[1],E),ev(e[2],E); return y-x if x<=y else ev(e[3],E)
    if k=='call': return run(e[1],[ev(x,E) for x in e[2]])
    if k=='none': return None
    if k=='some': return ('S',ev(e[1],E))
def ec(c,E):
    x,y=ev(c[1],E),ev(c[2],E); return {'<':x<y,'<=':x<=y,'==':x==y,'!=':x!=y,'>':x>y}[c[0]]
def eb(b,E):
    E=dict(E)
    for x in b[0]:
        if x[0]=='let': E[x[1]]=ev(x[2],E)
        elif x[0]=='ret':
            if ec(x[1],E): raise Ret(ev(x[2],E))
        elif x[0]=='if2':
            if ec(x[1],E):
                v=eb(x[2],E)
                if x[3]: raise Ret(v)
        else:
            for i in range(ev(x[1],E)):
                if ec(x[4],{**E,x[3]:i}): raise Ret(ev(x[2],{**E,x[3]:i}))
    return ev(b[1],E)
def run(f,A):
    try: return eb(f['body'],dict(zip(f['P'],A)))
    except Ret as r: return r.v
def one(seed):
    R=random.Random(seed); fns=[]
    for i in range(4): fns.append(gen(R,fns,'f%d'%i))
    t=''.join('fn %s(%s) -> %s { %s }\n'%(f['name'],', '.join(p+': usize' for p in f['P']),'Option<usize>' if f['opt'] else 'usize',tb(f['body'])) for f in fns)+'fn main() -> unit { unit }\n'
    p='/tmp/rf/%d.nl'%seed; open(p,'w').write(t)
    a=subprocess.run([NC,'--audit-summaries',p],capture_output=True,text=True)
    c=collections.Counter(); bad=[]
    c['exit %d'%a.returncode]+=1
    if a.returncode==5: bad.append((seed,'exit 5'))
    for l in a.stdout.splitlines():
        j=json.loads(l)
        if 'function' not in j or 'collected' not in j or j['function']=='main': continue
        f=fns[int(j['function'][1:])]
        for r in j['relations']:
            for k in r:
                if k!='place': c[k]+=1
        vals=[0,1,2,3,4,5,7,8,9,10,11,20,99,100,101,250]
        for _ in range(150):
            A=[R.choice(vals) for _ in f['P']]; v=run(f,A)
            for r in j['relations']:
                x=v
                if f['opt']:
                    var=1 if v is None else 2
                    var={'None':1,'Some':2}['None' if v is None else 'Some']
                    if r['place']=='.':
                        if r.get('variant',var)!=var and r['variant']!=(ORD[var]): bad.append((seed,f['name'],A,v,r))
                        if r.get('absent_variants',0)>>(ORD[var]-1)&1: bad.append((seed,f['name'],A,v,r))
                        continue
                    if v is None: continue
                    x=v[1]
                e=dict(zip(f['P'],A))
                ok=r.get('from',0)<=x<=r.get('to',x) and ('entry_value_of' not in r or e[r['entry_value_of']]==x) and all(x<=e[p] for p in r.get('at_most',[])) and all(x>=e[p] for p in r.get('at_least',[]))
                if not ok: bad.append((seed,f['name'],A,v,r))
    if not bad: os.unlink(p)
    return c,bad[:2]
ORD={1:1,2:2}
T=collections.Counter(); B=[]
with ThreadPoolExecutor(4) as ex:
    for c,b in ex.map(one,range(S,S+N)): T+=c; B+=b
print(dict(T)); print('WRONG',len(B),B[:6])
