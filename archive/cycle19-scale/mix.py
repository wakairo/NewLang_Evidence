"""mix.py COMPILER SEED COUNT [BASE] [--jobs N] [--each DIR] (DEEP=5 in the environment: five more levels of three calls): random programs that mix the new abilities (#2591): recursion, loops that
count or halve, the same function called again with known and unknown arguments, and an owned array that is exchanged for a longer one.
Each step is right or, about one time in six, a little wrong. A program that COMPILER accepts is run by an interpreter written from the
specification (pank.py here: that of cycle18-plain with the order of the operators). A run that breaks a condition is a FALSE ACCEPTANCE.
Then the C runs under ASan and UBSan and must give the same number and the same bytes. With BASE: programs that BASE accepts and COMPILER
does not (lost), and the other way round (new)."""
import sys,random,re,subprocess,tempfile,pathlib,collections,os
from concurrent.futures import ProcessPoolExecutor
sys.path.append(str(pathlib.Path(__file__).resolve().parent)); import pank
class G:
    def __init__(s,r): s.r=r; s.k=0; s.tag=collections.Counter()
    def new(s,p): s.k+=1; return f'{p}{s.k}'
    def bad(s,p=.16):
        b=s.r.random()<p; s.tag['weak']+=b; return b
    def lit(s): return f'usize({s.r.choice([0,1,2,3,5,8])})'
    def val(s,V): return s.r.choice(V) if s.r.random()<.8 else s.lit()
    def step(s,V,i,rec,own):
        r=s.r; q=r.random(); o=[]
        if q<.13:                                   # count the equal bytes
            c,j=s.new('c'),s.new('j'); s.tag['count']+=1; k=r.randint(0,3); end='j >= len(s)'.replace('j',j)
            start,cstart=r.choice([('0','0')]*4+[('1','0'),('0','1')])
            if r.random()<.5: body=f'if (read(element(s, {j})) == u8({k})) {{ continue({j} + usize(1), n{j} + usize(1)); }} else {{ continue({j} + usize(1), n{j}); }}'
            else: body=f'let m{j} = if (read(element(s, {j})) == u8({k})) {{ n{j} + usize(1) }} else {{ n{j} }}; continue({j} + usize(1), m{j});'
            if s.bad(.08): body=body.replace(f'n{j} + usize(1)',f'n{j} + usize(2)')
            o.append(f'let {c} = loop ({j} = usize({start}), n{j} = usize({cstart})) {{ if ({end}) {{ break n{j}; }} else {{ unit }}; {body} }};'); V.append(c)
            w=r.random()
            if w<.35: o.append(f'if ({c} == usize(0)) {{ return usize({r.randint(0,3)}); }} else {{ unit }};' if not s.bad() else 'unit;'); o.append(f'store(element(s, {c} - usize(1)), u8({r.randint(0,3)}));')
            elif w<.6: o.append(f'if ({c} {"<" if not s.bad() else "<="} len(s)) {{ store(element(s, {c}), u8({r.randint(0,3)})); }} else {{ unit }};')
            elif w<.75: x=s.new('x'); o.append(f'let {x} = len(s) - {c};'); V.append(x)
        elif q<.22:                                 # digits
            c,j=s.new('d'),s.new('j'); s.tag['digits']+=1; b=r.choice([2,3,10]); st=r.choice([0,1]) ; dv=f'usize({b})' if not s.bad() else r.choice(['usize(1) + usize(0)',s.val(V)])
            o.append(f'let {c} = loop ({j} = {s.val(V)}, n{j} = usize({st})) {{ if ({j} == usize(0)) {{ break n{j}; }} else {{ unit }}; continue({j} / {{ {dv} }}, n{j} + usize(1)); }};'); V.append(c)
        elif q<.34:                                 # search by halves
            c,j=s.new('p'),s.new('j'); s.tag['halves']+=1; hi='len(s)' if not s.bad() else r.choice([s.val(V),'{ len(s) + usize(1) }'.strip('{} ')])
            pre=''
            if r.random()<.3 and hi=='len(s)': hi=s.val(V); cond='>' if not s.bad() else '>='; pre=f'if ({hi} {cond} len(s)) {{ return usize(0); }} else {{ unit }};' if cond=='>' else ''
            if pre: o.append(pre)
            mid=r.choice([f'l{j} + {{ h{j} - l{j} }} / usize(2)']*4+[f'{{ l{j} + h{j} }} / usize(2)']); up=f'm{j} + usize(1)'
            o.append(f'let {c} = loop (l{j} = usize(0), h{j} = {hi}) {{ if (l{j} >= h{j}) {{ break l{j}; }} else {{ unit }}; let m{j} = {mid}; if (read(element(s, m{j})) < u8({r.randint(1,3)})) {{ continue({up}, h{j}); }} else {{ continue(l{j}, m{j}); }} }};'); V.append(c)
            if r.random()<.5: o.append(f'if ({c} {"<" if not s.bad() else "<="} len(s)) {{ store(element(s, {c}), u8({r.randint(0,3)})); }} else {{ unit }};')
        elif q<.44:                                 # rows and columns
            w,h,x=s.new('w'),s.new('h'),s.new('x'); s.tag['rows']+=1; a,b=s.val(V),s.val(V)
            o.append(f'let {w} = {s.val(V)};'); 
            if not s.bad(.08): o.append(f'if ({w} == usize(0)) {{ return usize(1); }} else {{ unit }};')
            o.append(f'let {h} = len(s) / {w};'); g=[f'{a} >= {w}',f'{b} >= {h}']; 
            if s.bad(): g.pop(r.randrange(2))
            r.shuffle(g); o.append(f'if ({" || ".join(g)}) {{ return usize(2); }} else {{ unit }};')
            o.append(f'let {x} = {b} * {w} + {a};'); o.append(f'store(element(s, {x}), u8({r.randint(0,3)}));'); V+=[w,h,x]
        elif q<.52:                                 # a divisor that was tested before
            d,x=s.val(V),s.new('q'); s.tag['divisor']+=1; f=s.new('f')
            o.append(r.choice([f'if ({d} == usize(0)) {{ return usize(0); }} else {{ unit }};',f'let {f} = {d} != usize(0); if ({f}) {{ unit }} else {{ return usize(0); }};']) if not s.bad() else 'unit;')
            if own and r.random()<.4: o.append(f'if ({s.val(V)} > usize(3)) {{ store(b@used, usize(0)); }} else {{ unit }};')
            o.append(f'let {x} = {s.val(V)} {r.choice("/%")} {d};'); V.append(x)
        elif q<.62:                                 # one byte
            x=s.val(V); s.tag['byte']+=1; o.append(f'if ({x} {"<" if not s.bad() else "<="} len(s)) {{ store(element(s, {x}), u8({r.randint(0,3)})); }} else {{ unit }};')
        elif q<.82 and (fs:=[k for k in range(i) if own or not s.own[k]]):                           # the same function again
            s.tag['call']+=1; k=r.choice(fs); f=f'h{k}'; x=s.val(V)
            for _ in range(r.choice((1,2,2,3))):
                y=s.new('r'); o.append(f'let {y} = {f}(s, {x}{", b" if s.own[k] else ""});'); V.append(y); x=r.choice([y,s.val(V),s.lit(),x])
        elif q<.93 and own:                                 # the owned array: write into it, or exchange it for a longer one
            u,z=s.new('uu'),s.new('z')
            if r.random()<.45:
                s.tag['put']+=1; o.append(f'let {u} = read(b@used); let {z} = array_span(b@data); if ({u} {"<" if not s.bad() else "<="} len({z})) {{ store(element({z}, {u}), u8({r.randint(0,3)})); store(b@used, {u} + usize(1)); }} else {{ unit }};')
            else:
                s.tag['exchange']+=1; n,l,old,j=s.new('n'),s.new('l'),s.new('o'),s.new('j'); stale=s.bad(.12); keep=s.bad(.08); late=s.bad(.12)
                o.append(f'let {l} = len(array_span(b@data));'+(f' let {z} = array_span(b@data);' if stale else ''))
                o.append(f'if ({l} > usize(40)) {{ return usize(4); }} else {{ unit }};')
                o.append(f'match try_heap_array<u8>({l} + {r.choice(["usize(4)","usize(1)",l])}) {{ None => {{ return usize(5); }}, Some({n}) => {{ '
                  +f'loan_write({n}) {{ |w{n}| let t{n} = array_span(w{n}); let f{n} = array_span(b@data); loop ({j} = usize(0)) {{ if ({j} >= {"len(f%s)"%n if not late else "len(t%s)"%n}) {{ break unit; }} else {{ unit }}; store(element(t{n}, {j}), read(element(f{n}, {j}))); continue({j} + usize(1)); }} }}; '
                  +f'let {old} = replace(b@data, {n}); '+(f'release_heap({old}); ' if not keep else '')+'}, };')
                if stale: o.append(f'if (usize(0) < len({z})) {{ store(element({z}, usize(0)), u8(1)); }} else {{ unit }};')
                V.append(l)
        elif rec:
            s.recurse(o,V,rec)
        else: x=s.new('x'); o.append(f'let {x} = {s.val(V)} / {s.lit().replace("(0)","(4)")};'); V.append(x)
        return o
    def recurse(s,o,V,rec):
        r=s.r; s.tag['recursion']+=1; f=r.choice(rec); y=s.new('r')
        how=r.random(); less='a - usize(1)' if how<.5 else 'a / usize(2)'
        if s.bad(.1): less='a - usize(2)'
        o.append(f'let {y} = {f}(s, {less});'); V.append(y)
        w=r.random()
        if w<.3: o.append(f'if ({y} {"<" if not s.bad() else "<="} len(s)) {{ store(element(s, {y}), u8({r.randint(0,3)})); }} else {{ unit }};')
        elif w<.4 and s.bad(1): o.append(f'store(element(s, {y}), u8(1));')
    def program(s):
        r=s.r; n=r.choice((1,2,2,3)); T=['struct Buf { data: HeapArray<u8>, used: usize }']; ring=r.random()<.45; at=r.randrange(n); two=ring and n>1 and r.random()<.3
        group=[at,(at+1)%n] if two else [at] if ring else []
        s.own=[i not in group and r.random()<.7 for i in range(n)]
        for i in range(n):
            own=s.own[i]; V=['a','len(s)']; o=[]; rec=[f'h{g}' for g in group] if i in group else []
            if rec and not s.bad(.06): o.append(f'if (a == usize(0)) {{ return usize({r.randint(0,3)}); }} else {{ unit }};')
            for _ in range(r.choice((0,1,1,2) if rec else (1,1,2,2))): o+=s.step(V,i,rec,own)
            if rec: s.recurse(o,V,[r.choice(rec)] if not two else [f'h{group[1] if i==group[0] else group[0]}'])
            if rec and r.random()<.3: o+=s.step(V,i,rec,own)
            T.append(f'fn h{i}(s: span<write,u8>, a: usize{", b: ref<write,Buf>" if own else ""}) -> usize {{\n    '+'\n    '.join(o)+f'\n    {s.val(V)}\n}}')
        for i in range(n,n+DEEP):         # --deep: levels that call the one before three times, so that the table of values fills
            own=s.own[i-1]; s.own.append(own); V=['a','len(s)']; o=[]; x=r.choice(['a','a',s.lit()])
            for j in range(3):
                y=s.new('r'); o.append(f'let {y} = h{i-1}(s, {x}{", b" if own else ""});'); V.append(y); x=r.choice([y,y,y,'a',s.lit()])
                if r.random()<.12: o+=s.step(V,i,[],own)
            T.append(f'fn h{i}(s: span<write,u8>, a: usize{", b: ref<write,Buf>" if own else ""}) -> usize {{\n    '+'\n    '.join(o)+f'\n    {r.choice(V)}\n}}')
        if DEEP: at=n; n+=DEEP
        c=[]; x=r.choice(['usize(0)','usize(0)','usize(3)','a']) if DEEP else 'a'; m=r.choice((1,2,3)); f=f'h{n-1}'
        for j in range(m): c.append(f'let v{j} = {f}(s, {x}{", w" if s.own[n-1] else ""});'); x=r.choice([s.lit(),f'v{j} / usize(2)',f'v{j}','a'])
        T.append(f'''export(c) fn go(nonnull s: span<write,u8>, a: usize) -> usize {{
    match try_heap_array<u8>(usize({r.choice((0,1,2,5))})) {{
        None => {{ usize(0) }},
        Some(d) => {{
            let b = Buf {{ data: d, used: usize(0) }};
            let r = loan_write(b) {{ |w| {" ".join(c)} v{m-1} }};
            let Buf {{ data, used }} = b;
            release_heap(data);
            r
        }},
    }}
}}'''); return '\n'.join(T)+'\n'
IN=[(l,a) for l in(0,1,2,3,7) for a in(0,1,2,3,6)]+[(3,50),(4,2**64-1)]
data=lambda l,a:[(l*7+a*3+i*i+i)%4 for i in range(l)]
DEEP=int(os.environ.get('DEEP','0'))      # DEEP=5: see program()
STEPS=60000 if not DEEP else 400000
def oracle(t):
    pr=pank.Program(t); res=[]
    class Long(Exception): pass
    ev=pr.ev
    def lim(e,env):
        if pr.steps>STEPS: raise Long
        return type(pr).ev(pr,e,env)
    pr.ev=lim
    for l,a in IN:
        c=[pank.Cell(('u8',v)) for v in data(l,a)]; pr.steps=0; S=pank.Span('write','u8',c,0,l)
        try: v=pr.call('go',[S,('usize',a)]); res.append((l,a,v[1],[x.v[1] for x in c]))
        except Long: res.append((l,a,None,None))
        except RecursionError: res.append((l,a,None,None))
        except pank.Trap as e: return 'undefined',(l,a,str(e))
    return 'fine',res
def ck(c,p):
    try: r=subprocess.run([c,'--check',p],capture_output=True,text=True,timeout=60)
    except subprocess.TimeoutExpired: return 'TIMEOUT'
    m=re.search(r'\[([A-Z0-9-]+)\]',r.stdout+r.stderr); return 'ok' if not r.returncode else m[1] if m and r.returncode==3 else f'crash {r.returncode}'
def one(j):
    comp,base,seed=j; r=random.Random(seed); g=G(r); t=g.program(); d=pathlib.Path(tempfile.mkdtemp()); p=d/'x.nl'; p.write_text(t)
    a=ck(comp,str(p)); b=ck(base,str(p)) if base else None; o=None; n=None
    try: o=oracle(t)
    except pank.Bad as e: o=('form',str(e))
    if a=='ok':
        n='no C' if subprocess.run([comp,'--emit-c-library',str(d/'x'),str(p)],capture_output=True).returncode else None
        if not n and o[0]=='fine':
            rows=[x for x in o[1] if x[2] is not None]
            m='#include "x.h"\n#include <stdio.h>\n#include <stdlib.h>\nint main(void){'+''.join('{uint8_t*s=malloc(%d);%s printf("%%zu",go(s,%d,%dULL));for(int i=0;i<%d;i++)printf(" %%d",s[i]);puts("");free(s);}'%(max(l,1),''.join(f's[{i}]={v};' for i,v in enumerate(data(l,x))),l,x,l) for l,x,_,_ in rows)+'return 0;}'
            (d/'m.c').write_text(m); c=subprocess.run(['cc','-std=gnu17','-w','-O1','-fsanitize=address,undefined','-fno-sanitize-recover=all','-I',str(d),str(d/'m.c'),str(d/'x.c'),'-o',str(d/'m')],capture_output=True,text=True)
            if c.returncode: n='cc '+c.stderr[:200]
            else:
                q=subprocess.run([str(d/'m')],capture_output=True,text=True); want=[' '.join(map(str,[v]+z)) for _,_,v,z in rows]
                n='right' if not q.returncode and q.stdout.split('\n')[:-1]==want else f'WRONG {q.returncode} {q.stderr[:200]} got {q.stdout[:80]!r} want {want[:3]}'
    subprocess.run(['rm','-rf',str(d)]); return seed,a,b,o[0],o[1] if o[0]!='fine' else None,n,dict(g.tag),t
def main():
    v=sys.argv[1:]; jobs=3; each=None
    if '--jobs' in v: i=v.index('--jobs'); jobs=int(v[i+1]); del v[i:i+2]
    if '--each' in v: i=v.index('--each'); each=pathlib.Path(v[i+1]); del v[i:i+2]; each.mkdir(exist_ok=True)
    comp,seed,count=v[0],int(v[1]),int(v[2]); base=v[3] if len(v)>3 else None; C=collections.Counter(); why=collections.Counter(); tags=collections.Counter(); alltags=collections.Counter()
    with ProcessPoolExecutor(jobs) as ex:
        for s,a,b,o,x,n,g,t in ex.map(one,[(comp,base,seed*1000000+i) for i in range(count)],chunksize=8):
            C['programs']+=1; C[o]+=1; C['accepted']+=a=='ok'; keep=None
            for k in g: alltags[k]+=o=='fine'; tags[k]+=o=='fine' and a=='ok'
            if o=='fine' and a!='ok': why[a]+=1
            if a.startswith(('crash','TIMEOUT')): keep='odd'; print('ODD',s,a)
            if o=='form': print('FORM',s,x); keep='form'
            if a=='ok' and o=='undefined': C['FALSE']+=1; keep='false'; print('FALSE ACCEPTANCE',s,x)
            if a=='ok' and n!='right' and o=='fine': C['native not right']+=1; keep='native'; print('NATIVE',s,n)
            if a=='ok' and n=='right': C['native right']+=1
            if base:
                if b=='ok' and a!='ok': C['lost']+=1; keep='lost'; print('LOST',s,a)
                if a=='ok' and b!='ok': C['new']+=1
                if b=='ok' and o=='undefined': C['false in base']+=1
            if keep and each: (each/f'{keep}-{s}.nl').write_text(t)
    print(dict(C)); print('fine but refused:',why.most_common(12)); print('fine and accepted, by part:',{k:f'{tags[k]}/{alltags[k]}' for k in sorted(alltags)})
if __name__=='__main__': main()
