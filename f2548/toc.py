# 検査を通ったら必ずCになる（#2543）。python3 toc.py [-v] newlangc
#  A：中を見ないCの型。受け取るだけ・中継・宣言だけ・Cへ渡す × read/write × 型1つ/2つ × typedef/struct × main の有無。GCC 14 と Clang で組み立てて動かす。
#     違う型の取り違えは、Pankの中・Cの宣言との照合・ヘッダを使うCの側、の3か所で止まること。
#  B：くり返しの中で、古い値に名前を付ける。名前の有無で同じ値、Pythonで計算した値とも同じ。古い値の範囲を誤る例は断る。
import sys,subprocess,tempfile,collections,itertools,os,re
CL=os.environ.get('CLANG','clang')
PH='#pragma once\n#include <stdint.h>\n#include <stddef.h>\ntypedef struct List { size_t v[3]; } List;\ntypedef struct Item { size_t v; } Item;\nstruct tag { size_t v; };\nstruct tug { size_t v; };\nsize_t rl(const List *); void wl(List *); size_t ri(const Item *); void wi(Item *); size_t rt(const struct tag *); void wt(struct tag *); size_t ru(const struct tug *); void wu(struct tug *);\n'
HC='#include "prod.h"\nsize_t rl(const List*p){return p->v[0];} void wl(List*p){p->v[0]+=10;} size_t ri(const Item*p){return p->v;} void wi(Item*p){p->v+=20;} size_t rt(const struct tag*p){return p->v;} void wt(struct tag*p){p->v+=30;} size_t ru(const struct tug*p){return p->v;} void wu(struct tug*p){p->v+=40;}\n'
TY={'List':('extern(c) type List;','List','rl','wl',10),'Item':('extern(c) type Item;','Item','ri','wi',20),'Tag':('extern(c, struct tag) type Tag;','struct tag','rt','wt',30),'Tug':('extern(c, struct tug) type Tug;','struct tug','ru','wu',40)}
def decl(t,m,call=''): r,w=TY[t][2:4]; return f'unchecked extern(c) fn {r}(l: ref<read,{t}>) -> usize;\n' if m=='read' else f'unchecked extern(c) fn {w}(l: ref<write,{t}>) -> unit;\n'
def lib(K,src,host,ccs=(('gcc-14','-std=c17'),(CL,'-std=c17')),ph=PH):
    with tempfile.TemporaryDirectory() as d:
        w=lambda f,x: open(f'{d}/{f}','w').write(x); w('i.nl',src); w('prod.h',ph); w('host.c',host)
        q=subprocess.run([K,'--check',d+'/i.nl'],capture_output=True,text=True); e=q.stderr
        if q.returncode: return ['refused '+e[e.find('[')+1:e.find(']')]]
        q=subprocess.run([K,'--emit-c-library',d+'/u',d+'/i.nl',*(['--c-header','prod.h'] if 'extern(c' in src else [])],capture_output=True,text=True)
        if q.returncode: return ['EMIT '+q.stderr[:160]]
        out=[]
        for cc,std in ccs:
            f=[x for x in('u.c','u_extern.c') if os.path.exists(f'{d}/{x}')]; bad=None
            for x in f+['host.c']:
                q=subprocess.run([cc,std,'-Wall','-Wextra','-Werror=incompatible-pointer-types','-I'+d,'-c',f'{d}/{x}','-o',f'{d}/{x}.o'],capture_output=True,text=True)
                if q.returncode: bad=('CC ' if x!='host.c' else 'HOST ')+cc+' '+(re.findall(r'error: .*',q.stderr) or [q.stderr[:200]])[0][:150]; break
            if bad: out.append(bad); continue
            q=subprocess.run(f'{cc} {d}/*.o -o {d}/x && {d}/x',shell=True,capture_output=True,text=True); out.append(q.stdout.strip() if q.returncode==0 else 'RUN '+q.stderr[:200])
        return out
def A(K,V,c):
    def say(n,r,good): c['A',good]+=1; (not good or V) and print('   ' if good else '!!!',n,r)
    for form,m,ts,main in itertools.product(('receive','relay','relay2','declared','some','pass'),('read','write'),(('List',),('Tag',),('List','Item'),('Item','List'),('Tag','Tug'),('List','Tag')),(0,1)):
        P=', '.join(f'nonnull p{j}: ref<{m},{t}>' for j,t in enumerate(ts)); Q=P.replace('nonnull ',''); a=', '.join(f'p{j}' for j in range(len(ts)))
        s=''.join(TY[t][0]+'\n' for t in ts); use=lambda t,j: f'{TY[t][2]}(p{j})' if m=='read' else f'{TY[t][3]}(p{j})'
        if form in('declared','some','pass'): s+=''.join(decl(t,m) for t in ts)
        call=list(enumerate(ts)) if form=='pass' else [(0,ts[0])] if form=='some' else []
        b=''.join(f'let x{j} = {use(t,j)}; ' if m=='read' else use(t,j)+'; ' for j,t in call)+(call and m=='read' and call[-1:] and f'x{call[-1][0]}' or 'usize(1)')
        if form.startswith('relay'): s+=f'fn h({Q}) -> usize {{ usize(1) }}\n'; b=f'h({a})'
        if form=='relay2': s+=f'fn g({Q}) -> usize {{ h({a}) }}\n'; b=f'g({a})'
        s+=f'export(c) fn go({P}) -> usize {{ {b} }}\n'+('fn main() -> unit { unit }\n' if main else '')
        vs=''.join(f'{TY[t][1]} v{j}={{{"{" if t=="List" else ""}{j+3}{"}" if t=="List" else ""}}}; ' for j,t in enumerate(ts)); ad=', '.join(f'&v{j}' for j in range(len(ts)))
        g=lambda j,t: f'v{j}.v'+('[0]' if t=='List' else '')
        want=' '.join([str(call[-1][0]+3) if call and m=='read' else '1']+[str(j+3+(TY[t][4] if (j,t) in call and m=='write' else 0)) for j,t in enumerate(ts)])
        host=HC+'#include "u.h"\n#include <stdio.h>\nint main(void){ '+vs+f'size_t r=go({ad}); printf("%zu'+' %zu'*len(ts)+'\\n",r,'+','.join(g(j,t) for j,t in enumerate(ts))+'); return 0; }\n'
        n=f'{form}/{m}/{"+".join(ts)}/{"main" if main else "nomain"}'
        r=lib(K,s,host); say(n+'/ok',r,r==[want,want])
        if not main and len(ts)==2:   # Cの側が、実引数を取り違える
            r=lib(K,s,host.replace(f'go({ad})','go(&v1, &v0)')); say(n+'/host-swapped/bad',r,len(r)==2 and all(x.startswith('HOST') for x in r))
    L='extern(c) type List;\nextern(c) type Item;\n'; G='export(c) fn go(nonnull l: ref<read,List>, nonnull i: ref<read,Item>) -> usize { %s }\n'
    for n,s in {'relay':L+'fn h(l: ref<read,Item>) -> usize { usize(1) }\n'+G%'h(l)','extern':L+decl('Item','read')+G%'ri(l)','swapped':L+'fn h(l: ref<read,List>, i: ref<read,Item>) -> usize { usize(1) }\n'+G%'h(i, l)','same-c-type':L+'extern(c, List) type L2;\nfn h(l: ref<read,L2>) -> usize { usize(1) }\n'+G%'h(l)','read-to-write':L+'fn h(l: ref<write,List>) -> usize { usize(1) }\n'+G%'h(l)','own-struct':L+'struct S { a: usize }\nfn h(l: ref<read,S>) -> usize { read(l@a) }\n'+G%'h(l)'}.items():
        r=lib(K,s,'int main(void){return 0;}\n'); say('mix/'+n+'/bad',r,r[0].startswith('refused'))
    for n,s in {'param':L+'unchecked extern(c, ri) fn q(l: ref<read,List>) -> usize;\n'+G%'q(l)','param-unused':L+'unchecked extern(c, ri) fn q(l: ref<read,List>) -> usize;\n'+G%'usize(1)','tag':'extern(c, struct List2) type List;\n'+decl('List','read')+'export(c) fn go(nonnull l: ref<read,List>) -> usize { rl(l) }\n','const':L+'unchecked extern(c, wl) fn q(l: ref<read,List>) -> usize;\n'+G%'q(l)'}.items():
        r=lib(K,s,'#include "prod.h"\nint main(void){return 0;}\n'); good=all(x.startswith('CC') for x in r)
        if 'unused' in n: print('  .' ,'mismatch/'+n,r[0][:90],'（呼ばない宣言。照合されなくてもよい）')
        else: say('mismatch/'+n+'/bad',r,good)
def B(K,V,c):
    FO={'lent-field':('let o = S { a: usize(0), b: usize(1) };','loan_write(o@a) { |w| replace(w, V) }','o@a'),'field':('let o = S { a: usize(0), b: usize(1) };','loan_write(o) { |w| replace(w@a, V) }','o@a'),'array':('let o = Array<usize,2>{usize(0), usize(1)};','loan_write(o) { |w| replace(element(array_span(w), usize(0)), V) }','loan_read(o) { |w| read(element(array_span(w), usize(0))) }'),'local':('let o = usize(0);','loan_write(o) { |w| replace(w, V) }','o'),'whole':('let o = S { a: usize(0), b: usize(1) };','loan_write(o) { |w| replace(w, S { a: V, b: usize(1) }) }','o@a')}
    NV={'const':('usize(6)',lambda p:6),'arm':('if (p < usize(2)) { usize(6) } else { usize(9) }',lambda p:6 if p<2 else 9),'counter':('p',lambda p:p),'param':('m',lambda p:5),'same':('usize(0)',lambda p:0)}
    for (f,(init,rep,get)),(v,(vt,vf)),old in itertools.product(FO.items(),NV.items(),('unnamed','named','named-used','named-last')):
        rp=rep.replace('V','v'); field='old@a' if f=='whole' else 'old'
        st={'unnamed':f'{rp};','named':f'let old = {rp};','named-used':f'let old = {rp}; if ({field} == usize(0)) {{ continue(p + usize(1), z); }} else {{ unit }};','named-last':f'let old = {rp}; let q9 = {field};'}[old]
        last='q9' if old=='named-last' else 'p'
        b=f'{init} let r = loop (p = usize(0), z = usize(0)) {{ if (p < n) {{ let v = {vt}; {st} continue(p + usize(1), {last}); }} else {{ break z; }} }}; let e = {get}; if (e < usize(100)) {{ if (r < usize(100)) {{ {{ r * usize(100) }} + e }} else {{ e }} }} else {{ e }}'
        s=f'struct S {{ a: usize, b: usize }}\nexport(c) fn go(n: usize, m: usize) -> usize {{ {b} }}\n'
        w=[]
        for n in(0,1,2,5):
            a=z=0
            for p in range(n):
                o=a; a=vf(p); z=z if old=='named-used' and o==0 else o if old=='named-last' else p
            w.append(z*100+a)
        r=lib(K,s,'#include "u.h"\n#include <stdio.h>\nint main(void){ printf("%zu %zu %zu %zu\\n",go(0,5),go(1,5),go(2,5),go(5,5)); return 0; }\n'); W=' '.join(map(str,w)); good=r==[W,W]
        ref=r[0].startswith('refused'); c['B','refused' if ref else good]+=1
        if ref or not good or V: print(' x ' if ref else '   ' if good else '!!!',f'old/{f}/{v}/{old}',r,W)
        # 古い値を、最初の回の値（0）だと思って添字に使う
        if old=='named' and v!='same':
            s=f'struct S {{ a: usize, b: usize }}\nexport(c) fn go(n: usize, m: usize, nonnull t: span<read,u8>) -> usize {{ if (len(t) == usize(3)) {{ unit }} else {{ return usize(0); }}; {init} loop (p = usize(0)) {{ if (p < n) {{ let v = {vt}; let old = {rp}; let y = read(element(t, {field})); continue(p + usize(1)); }} else {{ break p; }} }} }}\n'
            r=lib(K,s,'int main(void){return 0;}\n',()); good=bool(r) and r[0].startswith('refused'); c['B-bad',good]+=1
            if not good or V: print('   ' if good else '!!!',f'old/{f}/{v}/index/bad',r)
# mainで旧い経路に頼る形：u8、くり返しの変数が1つ、回数が定数
def B2(K,V,c):
    for t,times,old,vt,ln in itertools.product(('u8','u16','usize'),(1,2,4),('unnamed','named','named-read'),('arm','const','carry'),('field','whole')):
        val={'arm':f'if (p < usize(2)) {{ {t}(6) }} else {{ {t}(9) }}','const':f'{t}(6)','carry':'k'}[vt]; L='loan_write(o@b) { |w| replace(w, v) }' if ln=='field' else 'loan_write(o) { |w| replace(w@b, v) }'
        st={'unnamed':L+';','named':f'let old = {L};','named-read':f'let old = {L}; see(old);'}[old]
        b=f'let o = S {{ a: {t}(1), b: {t}(2) }}; let r = loop (p = usize(0)) {{ if (p < usize({times})) {{ let v = {val}; {st} continue(p + usize(1)); }} else {{ break p; }} }}; o@b'
        s=f'struct S {{ a: {t}, b: {t} }}\nfn see(x: {t}) -> unit {{ unit }}\nexport(c) fn go(k: {t}) -> {t} {{ {b} }}\n'
        W=str({'arm':6 if times<3 else 9,'const':6,'carry':5}[vt]); r=lib(K,s,'#include "u.h"\n#include <stdio.h>\nint main(void){ printf("%zu\\n",(size_t)go(5)); return 0; }\n'); good=r==[W,W]; ref=r[0].startswith('refused')
        c['B2',vt if ref else '','refused' if ref else good]+=1
        if not good or V: print(' x ' if ref else '   ' if good else '!!!',f'old2/{t}/{times}/{vt}/{ln}/{old}',r,W)
def B3(K,V,c):   # 受理してから生成で止まる、報告された形とその近所
    for t,f,n,old,rd in itertools.product(('u8','u16','usize'),'ab',(0,1,4),('let old = ',''),('unit','see(o@b)')):
        s=f'struct S {{ a: {t}, b: {t} }}\nfn see(x: {t}) -> unit {{ unit }}\nfn go() -> unit {{ let o = S {{ a: {t}(1), b: {t}(2) }}; let r = loop (p = usize(0)) {{ if (p < usize({n})) {{ let v = if (p < usize(2)) {{ {t}(6) }} else {{ {t}(9) }}; {old}loan_write(o@{f}) {{ |w| replace(w, v) }}; continue(p + usize(1)); }} else {{ break p; }} }}; {rd} }}\nfn main() -> unit {{ go() }}\n'
        with tempfile.TemporaryDirectory() as d:
            open(d+'/i.nl','w').write(s); q=subprocess.run([K,'--check',d+'/i.nl'],capture_output=True,text=True); e=q.stderr; n2=f'old3/{t}/{f}/{n}/{"named" if old else "unnamed"}/{rd}'
            if q.returncode: r='refused '+e[e.find('[')+1:e.find(']')]
            else:
                q=subprocess.run([K,'--emit-c17-to',d+'/o.c',d+'/i.nl'],capture_output=True,text=True); r='EMIT '+q.stderr[:60] if q.returncode else ' '.join(str(subprocess.run(f'{cc} -std=c17 {d}/o.c -o {d}/x && {d}/x',shell=True,capture_output=True).returncode) for cc in('gcc-14',CL))
        good=r=='0 0'; ref=r.startswith('refused'); c['B3','refused' if ref else good]+=1
        if not good or V: print(' x ' if ref else '   ' if good else '!!!',n2,r)
if __name__=='__main__':
    V='-v' in sys.argv
    for K in [a for a in sys.argv[1:] if a[0]!='-']:
        c=collections.Counter(); A(K,V,c); B(K,V,c); B2(K,V,c); B3(K,V,c); print(K,dict(c))
