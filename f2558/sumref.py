# 直和への ref を受けて match する関数（#2560 の文案 §26.14a）の反例。悪い例（bad）と近い正しい例（ok）の対。
#   python3 sumref.py [-v] newlangc…      正しい例はCにして、ASanとUBSanで動かす
import sys,re,subprocess,tempfile,os,collections
P='''sum In { P(u8), Q(u8), }
sum Out { A(In), B(u8), }
fn at(k: usize)->u8 { let t=Array<u8,3>{u8(0),u8(1),u8(2)}; loan_read(t){|z| let s=array_span(z); if (k < len(s)) { read(element(s,k)) } else { u8(0) }} }
'''
T='let t=Array<u8,3>{u8(7),u8(8),u8(9)}; loan_read(t){|z| let s=array_span(z); read(element(s,usize(%s)))}'
O='Option<u8>'; W=f'ref<write,{O}>'; R=f'ref<read,{O}>'
S={}
def fn(name,params,body,main,res='u8'): S[name]=P+f'fn f({params})->{res} {{ {body} }}\nfn main()->unit {{ {main} unit }}\n'
two=f'let a={O}::Some(u8(1)); let b={O}::Some(u8(9)); '
call=lambda x,y,m='write',n='write': two+(f'let r=loan_{m}(a){{|x| loan_{n}(b){{|y| f({x},{y})}}}};' if 'y' in (x,y) else f'let r=loan_{m}(a){{|x| f({x},{y})}};')
def pair(name,params,body,**k):
    fn(name+'/bad',params,body,call('x','x')); fn(name+'/ok',params,body,call('x','y')); fn(name+'/def-ok',params,body,'')
G=lambda s,none='u8(0)': f'match p {{ None => {{ {none} }}, Some(v) => {{ {s} }}, }}'
pp=f'p: {W}, g: {W}'
# payload の ref を持ったまま、別の引数から
pair('parent-store',pp,G(f'store(g,{O}::None); read(v)'))
pair('parent-replace',pp,G(f'let o=replace(g,{O}::None); read(v)'))
pair('parent-same-variant',pp,G(f'store(g,{O}::Some(u8(200))); read(v)'))
Z='match g { None => { unit }, Some(u) => { store(u,u8(0)); unit }, };'
pair('value-stale',pp,G(f'store(v,u8(5)); {Z} u8(10) / read(v)'))
pair('value-copied',pp,G(f'let n=read(v); if (n == u8(0)) {{ u8(0) }} else {{ {Z} u8(10) / n }}')); S['value-copied/alias-ok']=S.pop('value-copied/bad')
pair('late-write',pp,G('match g { None => { unit }, Some(u) => { store(u,u8(4)); unit }, }; store(v,u8(5)); u8(1)'))
S['late-write/bad']=S.pop('late-write/bad').replace('f(','f(',1); S['late-write/alias-free-choice']=S.pop('late-write/bad')   # 同じ中身への2回の書込みは、書き方として安全。受理でも拒否でもよい
for k,c in(('bad',call('x','x')),('bad2/bad',call('x','y')),('ok',call('x','y'))): fn('swap/'+k,pp,G('swap(p,g); read(v)' if 'bad' in k else 'let n=read(v); swap(p,g); n'),c)
pair('through',pp,G('h(g); read(v)')); 
for k in ('bad','ok','def-ok'): S['through/'+k]=S['through/'+k].replace('fn f(',f'fn h(g: {W})->unit {{ store(g,{O}::None); unit }}\nfn f(',1)
# どの variant か、の事実
pair('variant-again',pp,G(f'store(g,{O}::None); match p {{ None => {{ u8(1) }}, Some(w) => {{ read(w) }}, }}'))
S['variant-again/alias-ok']=S.pop('variant-again/bad')
fn('caller-variant/bad',f'g: {W}',f'store(g,{O}::Some(u8(0))); u8(0)',f'let a={O}::Some(u8(1)); let r=loan_write(a){{|x| f(x)}}; match a {{ None => {{ unit }}, Some(n) => {{ let q=u8(10) / n; unit }}, }};')
fn('caller-variant/ok',f'g: {R}','match g { None => { u8(0) }, Some(n) => { read(n) }, }',f'let a={O}::Some(u8(1)); let r=loan_read(a){{|x| f(x)}}; match a {{ None => {{ unit }}, Some(n) => {{ let q=u8(10) / n; unit }}, }};')
fn('caller-payload/bad',f'g: {W}','match g { None => { u8(0) }, Some(n) => { store(n,u8(0)); u8(1) }, }',f'let a={O}::Some(u8(1)); let r=loan_write(a){{|x| f(x)}}; match a {{ None => {{ unit }}, Some(n) => {{ let q=u8(10) / n; unit }}, }};')
fn('caller-held/bad',f'g: {W}',f'store(g,{O}::None); u8(0)',f'let a={O}::Some(u8(1)); let r=loan_write(a){{|x| match x {{ None => {{ u8(0) }}, Some(v) => {{ let q=f(x); read(v) }}, }}}};')
fn('caller-held/ok',f'g: {W}',f'store(g,{O}::None); u8(0)',f'let a={O}::Some(u8(1)); let r=loan_write(a){{|x| match x {{ None => {{ u8(0) }}, Some(v) => {{ let n=read(v); let q=f(x); n }}, }}}};')
# 入れ子：親と、その中の直和
nest='o: ref<write,Out>, i: ref<write,In>'
main=lambda c: f'let a=Out::A(In::P(u8(1))); let b=In::P(u8(1)); let r=loan_write(a){{|x| loan_write(b){{|y| match x {{ A(c) => {{ {c} }}, B(n) => {{ u8(0) }}, }}}}}};'
for k,c in(('bad','f(x,c)'),('ok','f(x,y)')):
    fn('nest-parent/'+k,nest,'match i { P(v) => { store(o,Out::B(u8(9))); read(v) }, Q(v) => { u8(0) }, }',main(c))
    fn('nest-variant/'+k,nest,'match i { P(v) => { match o { A(j) => { store(j,In::Q(u8(9))); unit }, B(n) => { unit }, }; read(v) }, Q(v) => { u8(0) }, }',main(c))
fn('nest-reverse/bad','o: ref<write,Out>, i: ref<write,In>','match o { A(j) => { match j { P(v) => { store(i,In::Q(u8(9))); read(v) }, Q(v) => { u8(0) }, } }, B(n) => { u8(0) }, }',main('f(x,c)'))
fn('payload-u8/bad',f'p: {W}, n: ref<write,u8>',f'store(p,{O}::None); read(n)',f'let a={O}::Some(u8(1)); let r=loan_write(a){{|x| match x {{ None => {{ u8(0) }}, Some(v) => {{ f(x,v) }}, }}}};')
fn('payload-u8/ok',f'p: {W}, n: ref<write,u8>',f'let k=read(n); store(p,{O}::None); k',f'let a={O}::Some(u8(1)); let r=loan_write(a){{|x| match x {{ None => {{ u8(0) }}, Some(v) => {{ f(x,v) }}, }}}};')
# 二周目、片腕、引数の途中
fn('second-lap/bad',pp,G(f'loop (i=usize(0)) {{ if (i < usize(2)) {{ let n=read(v); store(g,{O}::None); continue(i + usize(1)); }} else {{ break u8(1); }} }}'),call('x','x'))
fn('one-arm/bad',pp+', c: bool',G(f'if (c) {{ store(g,{O}::None); unit }} else {{ unit }}; read(v)'),two+'let r=loan_write(a){|x| f(x,x,true)};')
fn('arg-order/bad',f'n: ref<read,u8>, k: u8','read(n)',f'let a={O}::Some(u8(1)); let r=loan_write(a){{|x| match x {{ None => {{ u8(0) }}, Some(v) => {{ f(v,{{ store(x,{O}::None); u8(1) }}) }}, }}}};')
fn('two-calls/bad',pp,G(f'store(g,{O}::None); read(v)'),two+'let r=loan_write(a){|x| loan_write(b){|y| let q=f(x,y); f(x,x)}};')
fn('mode/bad',f'p: {R}',G('store(v,u8(3)); u8(1)'),two+'let r=loan_read(a){|x| f(x)};')
fn('choose/bad',pp,G(f'store(g,{O}::None); read(v)'),two+'let c=true; let r=loan_write(a){|x| loan_write(b){|y| let z=if (c) { x } else { y }; f(x,z)}};')
# 要素（#2556 が通すまでは、どれも断られる見込み）
el=lambda i,j: f'let a=Array<{O},3>{{{O}::Some(u8(1)),{O}::Some(u8(1)),{O}::Some(u8(1))}}; let r=loan_write(a){{|w| let s=array_span(w); f(element(s,{i}),element(s,{j}))}};'
bodies={'parent':G(f'store(g,{O}::None); read(v)'),'value':G(f'store(v,u8(5)); {Z} u8(10) / read(v)')}
for n,b in bodies.items():
    fn(f'elem-{n}/same/bad',pp,b,el('usize(1)','usize(1)')); fn(f'elem-{n}/differ/ok',pp,b,el('usize(1)','usize(2)'))
    S[f'elem-{n}/unknown/bad']=P+f'fn f({pp})->u8 {{ {b} }}\nfn g(i: usize, j: usize)->u8 {{ if (i < usize(3)) {{ if (j < usize(3)) {{ {el("i","j").replace("let r=","")[:-1]} }} else {{ u8(0) }} }} else {{ u8(0) }} }}\nfn main()->unit {{ let r=g(usize(1),usize(1)); unit }}\n'
    S[f'elem-{n}/less/ok']=P+f'fn f({pp})->u8 {{ {b} }}\nfn g(i: usize, j: usize)->u8 {{ if (i < j) {{ if (j < usize(3)) {{ {el("i","j").replace("let r=","")[:-1]} }} else {{ u8(0) }} }} else {{ u8(0) }} }}\nfn main()->unit {{ let r=g(usize(1),usize(2)); unit }}\n'
def run(k,t):
    with tempfile.TemporaryDirectory() as d:
        open(d+'/i.nl','w').write(t); q=subprocess.run([k,'--check','i.nl'],cwd=d,capture_output=True,text=True)
        if q.returncode: m=re.search(r'\[([\w-]+)\]',q.stderr); return m[1] if m else 'CRASH'
        q=subprocess.run([k,'--emit-c17-to','o.c','i.nl'],cwd=d,capture_output=True,text=True)
        if q.returncode: return 'OK Cにならない'
        q=subprocess.run(['gcc-14','-std=c17','-O2','-w','-fsanitize=address,undefined','-fno-sanitize-recover=all','o.c','-o','o'],cwd=d,capture_output=True,text=True)
        if q.returncode: return 'OK CCFAIL'
        q=subprocess.run(['./o'],cwd=d,capture_output=True,text=True); return 'OK' if not q.returncode and not q.stderr else 'OK 壊れた '+q.stderr[:80]
if __name__=='__main__':
    V='-v' in sys.argv
    for k in [a for a in sys.argv[1:] if a[0]!='-']:
        c=collections.Counter()
        for n,t in S.items():
            r=run(k,t); g=n.split('/')[-1]; bad=g=='bad'; ok=r[:2]=='OK'; c['悪い例を受理' if bad and ok else '悪い例を拒否' if bad else '正しい例を受理' if ok else '正しい例を拒否']+=1
            if V or bad and ok or 'OK ' in r: print('!!!' if bad and ok or 'OK ' in r else ' x ' if not bad and not ok else '   ',n,r)
        print(k,dict(c))
