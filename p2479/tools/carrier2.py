# usage: carrier.py compiler seed0 count [neg]
import random,sys,subprocess,os,tempfile
from concurrent.futures import ThreadPoolExecutor
TY={'Node':('Node { k: u16(%d), next: Option<ptr<Node>>::None }','r@k','u16'),'u8':('u8(%d)','r','u8'),'u32':('u32(%d)','r','u32'),'Pt':('Pt { x: u8(1), y: u16(%d) }','r@y','u16'),'usize':('usize(%d)','r','usize'),'bool':('true','r','bool')}
class G:
    def __init__(s,seed,neg):
        s.r=random.Random(seed); s.n=0; s.structs=[]; s.funs=[]; s.neg=neg; s.bad=None; s.ops=0; s.nog=0
        s.regs={}  # region -> dict(ty,state,dom,val)
        s.doms={}
        s.kinds=list(TY); s.kind=s.r.choice(['mis','dom','stale','fin','rdom','leak'])
    def id(s,p): s.n+=1; return p+str(s.n)
    # item kinds: ('A',reg) ('S',reg) ('D',dom) ('P',reg,inc) ('V',int) ('C',type,fields:{name:item})
    def ty(s,it):
        k=it[0]
        return {'A':'Allocation','S':'Storage','D':'LifetimeDomain','V':'u8'}.get(k) or (it[1] if k=='C' else 'ptr<%s>'%s.regs[it[1]]['ty'])
    def owner(s,it): return it[0] in 'ASD' or it[0]=='C'
    def grants(s,env,ind): pass
    def cleanup(s,env,snap=True):
        """release everything in env; returns statement text (names unique)"""
        import copy
        sv=(copy.deepcopy(s.regs),copy.deepcopy(s.doms)); e=dict(env); out=[]
        s.release_all(e,out); s.regs,s.doms=sv
        return ' '.join(out)
    def release_all(s,env,out):
        for v in [v for v in env if env[v][0]=='C']: s.unpack(env,v,out)
        for v in [v for v in env if env[v][0]=='P']:
            it=env[v]; g=s.regs[it[1]]
            if g['inc']==it[2] and g['live']:
                d=[x for x in env if env[x]==('D',g['dom'])]; s.destroy(env,v,d[0],out)
        for v in [v for v in env if env[v][0]=='A']: s.dealloc(env,v,[x for x in env if env[x]==('S',env[v][1])][0],out)
        for v in [v for v in env if env[v][0]=='D']: out.append('finalize_domain(%s);'%v); del env[v]
    def unpack(s,env,v,out):
        it=env.pop(v); f=list(it[2].items()); s.r.shuffle(f)
        out.append('let %s { %s } = %s;'%(it[1],', '.join(n for n,_ in f),v))
        for n,x in f: env[n]=x
    def destroy(s,env,p,d,out):
        g=s.regs[env[p][1]]; e=s.id('e'); w=s.id('w')
        out.append('let %s = loan_exclusive_read(%s) { |x| destroy(%s, x) }; let %s = erase_slot<%s>(%s);'%(e,d,p,w,g['ty'],e))
        g['live']=False; env[w]=('S',env[p][1])
    def dealloc(s,env,a,st,out):
        out.append('deallocate(%s, %s);'%(a,st)); del env[a]; del env[st]
    def pack(s,env,names,out,fn=False):
        t=s.id('T'); f=[]
        for n in names:
            f.append((s.id('f'),n))
        if s.r.random()<.5: f.append((s.id('f'),None))
        s.r.shuffle(f); order=f[:]; s.r.shuffle(order)
        items={}
        lit={}
        for fn_,n in f:
            if n is None: lit[fn_]=s.r.randrange(200); items[fn_]=('V',lit[fn_])
            else: items[fn_]=env[n]
        s.structs.append('struct %s { %s }'%(t,', '.join('%s: %s'%(a,s.ty(items[a])) for a,_ in f)))
        ex='%s { %s }'%(t,', '.join('%s: %s'%(a,n if n else 'u8(%d)'%lit[a]) for a,n in order))
        for n in names:
            if s.owner(env[n]): del env[n]
        return t,ex,('C',t,items)
    def step(s,env,out,depth):
        r=s.r; s.ops+=1
        D=[v for v in env if env[v][0]=='D']; S=[v for v in env if env[v][0]=='S']; A=[v for v in env if env[v][0]=='A']
        P=[v for v in env if env[v][0]=='P']; C=[v for v in env if env[v][0]=='C']; V=[v for v in env if env[v][0]=='V']
        live=[p for p in P if s.regs[env[p][1]]['live'] and s.regs[env[p][1]]['inc']==env[p][2] and any(env[d]==('D',s.regs[env[p][1]]['dom']) for d in D)]
        dom=lambda p:[d for d in D if env[d]==('D',s.regs[env[p][1]]['dom'])][0]
        c=r.choice(['grant','grant','dom','init','init','read','read','pack','pack','unpack','unpack','destroy','dealloc','fin','call','call','val'])
        if s.neg and s.bad is None and s.ops>(14 if s.kind=='leak' else 4):
            b=s.kind
            if b=='mis' and A and S:
                a,st=r.choice(A),r.choice(S)
                if env[a][1]!=env[st][1]: s.bad=b; s.dealloc(env,a,st,out); return
            if b in('dom','rdom') and live:
                p=r.choice(live); o=[d for d in D if d!=dom(p)]
                if o:
                    s.bad=b
                    if b=='dom': s.destroy(env,p,r.choice(o),out)
                    else: s.read(env,p,r.choice(o),out)
                    return
            if b=='stale' and D:
                q=[p for p in P if not(s.regs[env[p][1]]['live'] and s.regs[env[p][1]]['inc']==env[p][2])]
                if q: s.bad=b; s.read(env,r.choice(q),r.choice(D),out); return
            if b=='fin' and live:
                d=dom(r.choice(live)); s.bad=b; out.append('finalize_domain(%s);'%d); del env[d]; return
            if b=='leak' and (A or D or S): 
                x=r.choice(A+D+S); s.bad=b; del env[x]; return
        if c=='grant' and not s.nog and len(s.regs)<5:
            t=r.choice(s.kinds); 
            cl=s.cleanup(env); reg=len(s.regs)+1; s.regs[reg]=dict(ty=t,live=False,inc=0,dom=0,val=0)
            x={'allocation':('A',reg),'raw':('S',reg)}
            ty,ex,it=s.pack(x,['allocation','raw'],None); v=s.id('v')
            fn=s.ret
            arms=['None => { %s %s }'%(cl,fn),'Some(g) => { let OneBacking { allocation, raw } = g; %s }'%ex]
            if r.random()<.5: arms.reverse()
            out.append('let %s = match try_allocate_one<%s>() { %s, };'%(v,t,', '.join(arms))); env[v]=it
        elif c=='dom' and len(s.doms)<3:
            j=len(s.doms)+1; s.doms[j]=1; d=s.id('d'); out.append('let %s = lifetime_domain();'%d); env[d]=('D',j)
        elif c=='init' and S and D:
            st,d=r.choice(S),r.choice(D); g=s.regs[env[st][1]]; p=s.id('p'); sl=s.id('s'); g['val']=r.randrange(200)
            lit=TY[g['ty']][0]; lit=lit%g['val'] if '%d' in lit else lit
            out.append('let %s = into_slot<%s>(%s); let %s = loan_read(%s) { |s| initialize(%s, %s, s) };'%(sl,g['ty'],st,p,d,sl,lit))
            g.update(live=True,inc=g['inc']+1,dom=env[d][1]); env[p]=('P',env[st][1],g['inc']); del env[st]
        elif c=='read' and live:
            p=r.choice(live); s.read(env,p,dom(p),out)
        elif c=='pack':
            own=A+S+D; 
            if own:
                k=r.sample(own,r.randint(1,len(own))); k+=[p for p in P if r.random()<.6][:3]; k+=[v for v in V if r.random()<.3][:1]
                t,ex,it=s.pack(env,k,out); v=s.id('v')
                if r.random()<.4:
                    f=s.id('i'); s.funs.append('fn %s(x: %s) -> %s { x }'%(f,t,t)); ex='%s(%s)'%(f,ex)
                out.append('let %s = %s;'%(v,ex)); env[v]=it
        elif c=='unpack' and C: s.unpack(env,r.choice(C),out)
        elif c=='val' and V:
            v=r.choice(V); out.append('assert(%s == u8(%d));'%(v,env[v][1]))
        elif c=='destroy' and live and r.random()<.6: p=r.choice(live); s.destroy(env,p,dom(p),out)
        elif c=='dealloc':
            z=[(a,st) for a in A for st in S if env[a][1]==env[st][1]]
            if z and r.random()<.6: s.dealloc(env,*r.choice(z),out)
        elif c=='fin' and D:
            d=r.choice(D)
            if not any(g['live'] and g['dom']==env[d][1] for g in s.regs.values()): out.append('finalize_domain(%s);'%d); del env[d]
        elif c=='call' and depth<2 and C:
            args=r.sample(C,r.randint(1,min(2,len(C)))); D2=[d for d in D if r.random()<.5][:1]; A2=[a for a in A if r.random()<.5][:1]
            args+=D2+A2; r.shuffle(args)
            inner={}; ps=[]
            for a in args: q=s.id('q'); inner[q]=env.pop(a); ps.append('%s: %s'%(q,s.ty(inner[q])))
            body=[]; 
            # grants in a callee cannot return a carrier on None, so only nongrant steps
            sv=s.kinds,s.ret
            before=len(s.regs); s_nog=True
            for _ in range(r.randint(1,6)):
                if r.random()<.9: s.stepn(inner,body,depth+1)
            f=s.id('h')
            if s.bad=='leak' and False: pass
            own=[v for v in inner if s.owner(inner[v])]
            nested=[v for v in own if inner[v][0]=='C']
            while nested:
                for v in nested: s.unpack(inner,v,body)
                nested=[v for v in inner if inner[v][0]=='C']
            own=[v for v in inner if s.owner(inner[v])]
            ptr=[v for v in inner if inner[v][0]=='P'][:4]
            if len(own)+len(ptr)>10: ptr=[]
            call='%s(%s)'%(f,', '.join(args))
            if not own: s.funs.append('fn %s(%s) -> unit { %s }'%(f,', '.join(ps),' '.join(body))); out.append(call+';')
            elif len(own)==1 and inner[own[0]][0] in 'DA':
                s.funs.append('fn %s(%s) -> %s { %s %s }'%(f,', '.join(ps),s.ty(inner[own[0]]),' '.join(body),own[0])); v=s.id('v'); out.append('let %s = %s;'%(v,call)); env[v]=inner[own[0]]
            else:
                t,ex,it=s.pack(inner,own+ptr,body)
                s.funs.append('fn %s(%s) -> %s { %s %s }'%(f,', '.join(ps),t,' '.join(body),ex)); v=s.id('v'); out.append('let %s = %s;'%(v,call)); env[v]=it
    def stepn(s,env,out,depth):
        s.nog+=1; s.step(env,out,depth); s.nog-=1
    def read(s,env,p,d,out):
        g=s.regs[env[p][1]]; k=s.id('k'); T=TY[g['ty']]
        fld=T[1]
        out.append('let %s = loan_read(%s) { |s| let r = ref_from_ptr(read, %s, s); read(%s) };'%(k,d,p,fld))
        out.append('assert(%s%s);'%(k,'' if T[2]=='bool' else ' == %s(%d)'%(T[2],g['val'])))
    def prog(s):
        s.ret='return unit;'
        env={}; out=[]
        for _ in range(s.r.randint(6,26) if not s.neg else s.r.randint(18,45)): s.step(env,out,0)
        if s.bad!='leak' or True:
            try: s.release_all(env,out)
            except (IndexError,KeyError):
                if not s.bad: raise
        return 'struct Node { k: u16, next: Option<ptr<Node>> }\nstruct Pt { x: u8, y: u16 }\n'+'\n'.join(s.structs+s.funs)+'\nfn main() -> unit { '+'\n    '.join(out)+' unit }\n'
PRE='''fn zrelay(g: OneBacking) -> OneBacking { g }
fn zhold(g: OneBacking) -> OneBacking { let OneBacking { allocation, raw } = match try_allocate_one<usize>() { None => { return g; }, Some(o) => { o }, }; deallocate(allocation, raw); zrelay(g) }
fn zdom(d: LifetimeDomain) -> LifetimeDomain { d }
fn zscr(d: LifetimeDomain) -> LifetimeDomain { let g = match try_allocate_one<u8>() { None => { return zdom(d); }, Some(o) => { zhold(o) }, }; let OneBacking { allocation, raw } = g; deallocate(allocation, raw); d }
'''
def relayed(src,seed):
    """Same program with grants and Domains sent through functions on the way."""
    import re
    r=random.Random(seed)
    f=lambda m:m[1]+r.choice(['%s','zrelay(%s)','zhold(%s)','zhold(zrelay(%s))'])%m[2]+';'
    src=re.sub(r'(let OneBacking \{ allocation, raw \} = )(\w+);',f,src)
    g=lambda m:'finalize_domain('+r.choice(['%s','zdom(%s)','zscr(%s)','zscr(zdom(%s))'])%m[1]+')'
    src=re.sub(r'finalize_domain\((\w+)\)',g,src)
    return PRE+src
def one(a):
    comp,seed,neg=a; g=G(seed,neg)
    try: src=g.prog()
    except Exception as e:
        if neg: return None
        raise
    if neg and not g.bad: return None
    src=relayed(src,seed)
    with tempfile.TemporaryDirectory() as t:
        f=t+'/a.nl'; open(f,'w').write(src)
        def r(*c):
            try: p=subprocess.run(c,capture_output=True,timeout=60); return p.returncode,p.stdout,p.stderr
            except subprocess.TimeoutExpired: return -9,b'',b'timeout'
        c=r(comp,f)
        d=c[2].split(b'\n')[0].decode()[-170:].split('a.nl:')[-1]
        if neg:
            if c[0]==0: return 'FALSE-ACCEPT',seed,g.bad,src
            return 'neg-'+g.bad+' '+d.split('[')[-1].split(']')[0],seed,d,None
        if c[0]: return 'REJECT '+d.split('[')[-1].split(']')[0],seed,d,src
        open(t+'/a.c','wb').write(c[1])
        z=r('gcc-14','-std=c17','-pedantic-errors','-Wall','-Wextra','-Werror','-O1','-fsanitize=address,undefined','-fno-sanitize-recover=all',t+'/a.c','-o',t+'/a')
        if z[0]: return 'CCFAIL',seed,z[2].decode()[:300],src
        z=r(t+'/a')
        return ('ok' if z[0]==0 else 'RUNFAIL'),seed,z[2].decode()[:300],src if z[0] else None
if __name__=='__main__':
    comp,s0,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); neg=len(sys.argv)>4
    cnt={}; ex={}
    with ThreadPoolExecutor(4) as p:
        for x in p.map(one,[(comp,s,neg) for s in range(s0,s0+n)]):
            if x is None: continue
            cnt[x[0]]=cnt.get(x[0],0)+1
            if x[3] and len(x[3])<ex.get(x[0],(0,'',' '*10**6))[2].__len__(): ex[x[0]]=x[1:]
    for k,v in sorted(cnt.items(),key=lambda z:-z[1]): print(v,k,ex.get(k,('','',''))[0],ex.get(k,('','',''))[1])
    for k,v in ex.items(): open('/home/user/w/fz/ex-%s-%s.nl'%('neg' if neg else 'pos',k.replace(' ','_')[:50]),'w').write(v[2])
