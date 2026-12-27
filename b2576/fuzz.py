import random,sys,subprocess,os,itertools,collections,re,tempfile
from concurrent.futures import ThreadPoolExecutor
CC,FIRST,N=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
KEEP=len(sys.argv)>4
class Bad(Exception): pass
class Stop(Exception): pass
TY=[('A',1,'struct A { x: u8 }'),('B',4,'struct B { x: u32 }'),('D',8,'struct D { x: u32, y: u8 }')]
def gen(seed):
    r=random.Random(seed); names=itertools.count()
    S={'s':r.choice(TY[1:]),'d':r.choice(TY)}
    def off(vs,L,top):
        if vs and r.random()<.45: return r.choice(vs)
        return r.choice([0,1,2,3,L-1,L-1] + ([L] if r.random()<.15 else []))
    def stmt(vs,depth,loop):
        q=r.random(); st=r.choice('ssd'); L=S[st][1]
        if q<.36: return ('W',st,off(vs,L,0),r.randrange(1,256))
        if q<.56: return ('R',st,off(vs,L,0))
        if q<.70:
            b=r.choice('ssd'); a=st; m=min(S[a][1],S[b][1])
            return ('C',a,r.choice([0,0,1]) if r.random()<.7 else off(vs,S[a][1],1),b,r.choice([0,0,1,2]) if r.random()<.7 else off(vs,S[b][1],1),
                    r.choice([0,1,1,2,3,m]) if r.random()<.8 or not vs else r.choice(vs))
        if q<.78 and vs: return ('L','j%d'%next(names),r.choice(vs))
        if q<.93 and depth<3:
            c=r.choice(['c']+[('<',v,r.choice([1,2,3,4,'len_s','len_d'])) for v in vs]*2) if vs else 'c'
            return ('I',c,block(vs,depth+1,loop),block(vs,depth+1,loop))
        if not loop and depth<3:
            i='i%d'%next(names); return ('O',i,r.choice(['len_'+st,1,2,3]),block(vs+[i],depth+1,True))
        return ('W',st,off(vs,L,0),r.randrange(1,256))
    def block(vs,depth,loop):
        out=[];vs=list(vs)
        for _ in range(r.choice([1,1,2,2,3]) if depth else r.randrange(2,8)):
            x=stmt(vs,depth,loop); out.append(x)
            if x[0]=='L': vs.append(x[1])
        return out
    pre=[]
    for v in 'km':
        if r.random()<.75: pre.append(('A',v,r.choice([1,2,4,'len_s','len_d'])))
    if r.random()<.5:
        a=r.choice('sd'); pre+=[('W',a,i,r.randrange(256)) for i in range(S[a][1])]
    return S,pre+block(['k','m'],0,False)
def src(S,body):
    cnt=itertools.count()
    def o(x): return x if isinstance(x,str) and not x.startswith('len_') else 'storage_len(%s)'%x[4:] if isinstance(x,str) else 'usize(%d)'%x
    def out(b,p):
        t=''
        for x in b:
            if x[0]=='W': t+=p+'storage_write_byte(%s, %s, byte(u8(%d)));\n'%(x[1],o(x[2]),x[3])
            elif x[0]=='R':
                n=next(cnt)
                t+=p+f'let v{n} = storage_read_byte({x[1]}, {o(x[2])});\n{p}let a{n} = loan_read(acc) {{ |r| read(r) }};\n{p}let b{n} = a{n} % u32(65521);\n{p}let e{n} = b{n} * u32(31);\n{p}let u{n} = u8(v{n});\n{p}let w{n} = u32(u{n});\n{p}loan_write(acc) {{ |w| store(w, e{n} + w{n}) }};\n'
            elif x[0]=='C': t+=p+'copy_raw_bytes(%s, %s, %s, %s, %s);\n'%(x[1],o(x[2]),x[3],o(x[4]),o(x[5]))
            elif x[0]=='L': t+=p+'let %s = %s;\n'%(x[1],x[2])
            elif x[0]=='A':
                n=next(cnt); t+=p+f'let l{n} = {o(x[2])};\n{p}assert({x[1]} < l{n});\n'
            elif x[0]=='I':
                c='c' if x[1]=='c' else '%s < %s'%(x[1][1],o(x[1][2]))
                t+=p+f'if ({c}) {{\n'+out(x[2],p+'  ')+p+'  unit\n'+p+'} else {\n'+out(x[3],p+'  ')+p+'  unit\n'+p+'};\n'
            elif x[0]=='O':
                n=next(cnt); t+=p+f'let z{n} = loop ({x[1]} = usize(0)) {{\n{p} if ({x[1]} < {o(x[2])}) {{\n'+out(x[3],p+'  ')+f'{p}  continue({x[1]} + usize(1));\n{p} }} else {{ break {x[1]}; }}\n{p}}};\n'
        return t
    T=dict((t[0],t) for t in TY); decl='\n'.join(t[2] for t in TY)
    return decl+f'''
export(c) fn work(k: usize, m: usize, c: bool) -> u32 {{
  let acc = u32(0);
  match try_allocate_one<{S['s'][0]}>() {{ None => {{ unit }}, Some(g) => {{
    let OneBacking {{ allocation, raw }} = g;
    match try_allocate_one<{S['d'][0]}>() {{ None => {{ unit }}, Some(h) => {{
      let OneBacking {{ allocation: allocation2, raw: raw2 }} = h;
      loan_read(raw) {{ |s| loan_read(raw2) {{ |d|
{out(body,'        ')}        unit
      }} }};
      deallocate(allocation2, raw2);
      unit
    }}, }};
    deallocate(allocation, raw);
    unit
  }}, }};
  loan_read(acc) {{ |r| read(r) }}
}}
'''
def run(S,body,k,m,c):
    mem={a:[None]*S[a][1] for a in 'sd'}; acc=[0]; env={'k':k,'m':m,'c':c,'len_s':S['s'][1],'len_d':S['d'][1]}
    def o(x): return env[x] if isinstance(x,str) else x
    def go(b):
        for x in b:
            if x[0]=='W':
                i=o(x[2])
                if i>=S[x[1]][1]: raise Bad('oob')
                mem[x[1]][i]=x[3]
            elif x[0]=='R':
                i=o(x[2])
                if i>=S[x[1]][1]: raise Bad('oob')
                if mem[x[1]][i] is None: raise Bad('undef')
                acc[0]=(acc[0]%65521)*31+mem[x[1]][i]
            elif x[0]=='C':
                a,b2,n=o(x[2]),o(x[4]),o(x[5])
                if a+n>S[x[1]][1] or b2+n>S[x[3]][1]: raise Bad('oobcopy')
                mem[x[1]][a:a+n]=mem[x[3]][b2:b2+n]
            elif x[0]=='L': env[x[1]]=env[x[2]]
            elif x[0]=='A':
                if not env[x[1]]<o(x[2]): raise Stop
            elif x[0]=='I':
                go(x[2] if (c if x[1]=='c' else env[x[1][1]]<o(x[1][2])) else x[3])
            elif x[0]=='O':
                for i in range(o(x[2])): env[x[1]]=i; go(x[3])
    try: go(body)
    except Stop: return None
    return acc[0]
IN=[(k,m,c) for k in (0,1,2,3,4,7,8,2**63) for m in (0,1,2,3,4,7,8,2**64-1) for c in (0,1)]
def one(seed):
    S,b=gen(seed); t=src(S,b); bad=None; exp=[]
    for i in IN:
        try: exp.append(run(S,b,*i))
        except Bad as e: bad=str(e); break
    d=tempfile.mkdtemp(prefix='f76'); 
    try:
        open(d+'/a.nl','w').write(t)
        r=subprocess.run([CC,'--emit-c-library',d+'/o',d+'/a.nl'],capture_output=True,text=True)
        m=re.search(r'\[([A-Z0-9-]+)\]',r.stderr); code=m.group(1) if m else 'rc%d'%r.returncode
        if r.returncode: 
            if r.returncode not in(1,3) or 'INTERNAL' in code or 'BACKEND' in code: return seed,'!CRASH '+code
            return seed,('rej-bad ' if bad else 'rej-safe ')+code
        if bad: return seed,'!WRONG-ACCEPT '+bad
        chk=''.join('if(work(%dull,%dull,%d)!=%du)return %d;'%(*i,e,1+n%100) for n,(i,e) in enumerate(zip(IN,exp)) if e is not None)
        open(d+'/m.c','w').write('#include <stdint.h>\n#include <stddef.h>\n#include <stdbool.h>\n#include "o.h"\nint main(void){%s return 0;}'%chk)
        cc,fl=[('gcc-14',['-O1','-fsanitize=address,undefined','-fno-sanitize-recover=all']),('clang',['-O3']),('gcc-14',['-O3']),('clang',['-O1','-fsanitize=undefined','-fsanitize-trap=undefined'])][seed%4]
        q=subprocess.run([cc,'-std=c17','-w',*fl,d+'/o.c',d+'/m.c','-o',d+'/x'],capture_output=True,text=True)
        if q.returncode: return seed,'!CC '+q.stderr[:300]
        q=subprocess.run([d+'/x'],capture_output=True,text=True)
        return seed,'ok' if q.returncode==0 else '!RUN %d %s'%(q.returncode,q.stderr[:200])
    finally:
        subprocess.run(['rm','-rf',d])
if __name__=='__main__':
    if KEEP: S,b=gen(FIRST); print(src(S,b)); print(one(FIRST)); sys.exit()
    C=collections.Counter(); ex={}
    with ThreadPoolExecutor(4) as e:
        for s,v in e.map(one,range(FIRST,FIRST+N)):
            C[v]+=1; ex.setdefault(v,[]).append(s)
    for v,n in C.most_common(): print(n,v,ex[v][:6])
