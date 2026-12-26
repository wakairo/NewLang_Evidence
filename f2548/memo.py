# 証明の答えを覚える変更（#2545）の反例。同じ問いを、答えの違う2つの状況で、続けて出す。設計の説明を読む前に作った。
#   python3 memo.py [-v] newlangc…           誤りを受理したら !!!、正しい例を断ったら  x 
#   python3 memo.py --same 古い 新しい       判定・診断・生成Cの違いを1件ずつ出す（0件でなければならない）
# 状況 A では答えは「はい」、B では「いいえ」。A の後の B、B だけ、A の後の A' を、続けて書く・別の腕・別のくり返し・別の関数・別の呼出しに置く。
import sys,subprocess,collections,itertools,re,os,tempfile
D='''struct R { a: usize, b: usize }
sum V { P(usize), Q(usize), N }
fn see(x: u8) -> unit { unit }
fn use(x: usize) -> unit { unit }
fn upd(r: ref<write,R>, v: usize) -> unit { store(r@a, v) }
'''
SIG='s: span<read,u8>, t: span<read,u8>, r: ref<write,R>, i: usize, j: usize, n: usize, x: u8, z: u32, c: bool, v: V'
ARG='s, t, r, i, j, n, x, z, c, v'
# 問い：(式, それを正しくする条件)
Q={
'elem':('see(read(element(s, i)));','i < len(s)'),
'elem2':('see(read(element(s, i + usize(1))));','i < n',' if (n < len(s)) { unit } else { return unit; };'),
'sub':('use(n - i);','i <= n'),
'add':('use(i + usize(1));','i < n'),
'div':('use(n / i);','usize(0) < i'),
'span':('use(len(subspan(s, i, n)));','i <= len(s)',' if (n <= len(s)) { unit } else { return unit; }; if (i <= len(s) - n) { unit } else { return unit; };'),
'conv':('see(u8(z));','z < u32(256)'),
'mul':('use(i * usize(8));','i < usize(1000)'),
}
del Q['span']; Q['span']=('use(len(subspan(s, usize(0), i)));','i <= len(s)')
E1='let e = Array<u8,256>{};'
def put(*b): return ' '.join(b)
def G(q,e): return f'if ({q[1]}) {{ {e} unit }} else {{ unit }};'
def fn(name,b,ret='unit'): return f'fn {name}({SIG}) -> {ret} {{ {b} unit }}\n'
def prog(b,h=''): return D+h+fn('f',b)+'fn main() -> unit { unit }\n'
S={}
for k,q in Q.items():
    pre=q[2] if len(q)>2 else ''; A=G(q,q[0]); B=q[0]; EL=f'if ({q[1]}) {{ unit }} else {{ {B} unit }};'
    W=lambda b: pre+' '+b
    S[f'{k}/seq/AA/ok']=prog(W(A+' '+A)); S[f'{k}/seq/AB/bad']=prog(W(A+' '+B)); S[f'{k}/seq/ABA/bad']=prog(W(A+' '+B+' '+A))
    S[f'{k}/twice-in/ok']=prog(W(G(q,q[0]+' '+q[0]))); S[f'{k}/else/bad']=prog(W(A+' '+EL))
    S[f'{k}/early/ok']=prog(W(f'if ({q[1]}) {{ unit }} else {{ return unit; }}; {B} {B}'))
    S[f'{k}/early-lost/bad']=prog(W(f'if (c) {{ if ({q[1]}) {{ unit }} else {{ return unit; }}; {B} unit }} else {{ unit }}; {B}'))
    S[f'{k}/arms/bad']=prog(W(f'if (c) {{ {A} unit }} else {{ {B} unit }};')); S[f'{k}/arms/ok']=prog(W(f'if (c) {{ {A} unit }} else {{ {A} unit }};'))
    S[f'{k}/match/bad']=prog(W(f'match v {{ P(p) => {{ {A} unit }}, Q(p) => {{ {A} unit }}, N => {{ {B} unit }}, }};')); S[f'{k}/match/ok']=prog(W(f'match v {{ P(p) => {{ {A} unit }}, Q(p) => {{ {A} unit }}, N => {{ {A} unit }}, }};'))
    # 別の関数と、別の呼出し（呼ばれる側の本体は、実引数の値ごとに調べ直される）
    S[f'{k}/func/bad']=prog(W(A),fn('g',W(A))+fn('h',W(B))); S[f'{k}/func/ok']=prog(W(A),fn('g',W(A))+fn('h',W(A)))
    S[f'{k}/callee/bad']=prog(W(G(q,f'g({ARG});')+f' g({ARG});'),fn('g',B if not pre else W(B)))
    S[f'{k}/callee/ok']=prog(W(f'g({ARG}); g({ARG});'),fn('g',W(A)))
    # くり返し：外の条件で守られた1つ目と、守られない2つ目。文は同じ
    LP=lambda b: f'loop (k = usize(0)) {{ {b} if (k < usize(3)) {{ continue(k + usize(1)); }} else {{ break unit; }} }};'
    S[f'{k}/loop/ok']=prog(W(G(q,LP(B))+' '+LP(A))); S[f'{k}/loop/bad']=prog(W(G(q,LP(B))+' '+LP(B))); S[f'{k}/loop-seq/bad']=prog(W(LP(A+' '+B)))
    S[f'{k}/nest/bad']=prog(W(LP(A+' '+LP(B))))
# 値が替わる：同じ場所、違う版
def fld(use,cond,w): return f'let o = R {{ a: i, b: j }}; if ({cond}) {{ {use} {w} {use} unit }} else {{ unit }};'
LW=lambda b: f'loan_write(o) {{ |w| {b} }};'
for u,(use,cond,zero) in {'elem':('see(read(element(s, o@a)));','o@a < len(s)',1),'sub':('use(n - o@a);','o@a <= n',0),'span':('use(len(subspan(s, usize(0), o@a)));','o@a <= len(s)',0)}.items():
    for n,w,ok in(('none','',1),('store',LW('store(w@a, j)'),0),('store-other',LW('store(w@b, j)'),1),('call',LW('upd(w, j)'),0),('arm','if (c) { '+LW('store(w@a, j)')+' unit } else { unit };',0),('store-same',LW('store(w@a, i)'),1),('replace','let old = loan_write(o) { |w| replace(w@a, j) };',0),('whole',LW('store(w, R { a: j, b: i })'),0)):
        S[f'field/{u}/{n}/'+('ok' if ok else 'bad')]=prog(fld(use,cond,w))
# 似た問い：定数、狭義と広義、型の上限、長さの違う範囲、向き
LIKE={
'len-const':('let a = Array<u8,3>{u8(0),u8(1),u8(2)}; let b = Array<u8,2>{u8(0),u8(1)}; loan_read(a) { |p| loan_read(b) { |q| if (i < usize(3)) { see(read(element(array_span(p), i))); see(read(element(array_span(%s), i))) } else { unit } } };','p','q'),
'other-span':('if (i < len(s)) { see(read(element(s, i))); see(read(element(%s, i))) } else { unit };','s','t'),
'other-index':('if (i < len(s)) { see(read(element(s, i))); see(read(element(s, %s))) } else { unit };','i','j'),
'strict':('if (i <= len(s)) { use(len(s) - i); use(len(subspan(s, usize(0), i))); if (i %s len(s)) { see(read(element(s, i))) } else { unit } } else { unit };','<','<='),
'plus':('if (i < len(s)) { use(i + usize(1)); use(i + usize(%s)) } else { unit };','1','2'),
'minus':('if (i < n) { let w = n - i; use(w - usize(%s)) } else { unit };','1','2'),
'swap':('if (i <= n) { use(n - i); use(%s) } else { unit };','n - i','i - n'),
'u8-max':('if (len(s) == usize(256)) { see(read(element(s, usize(x)))); see(read(element(s, %s))) } else { unit };','usize(x)','usize(z)'),
'copy':('let g = i; if (g < len(s)) { see(read(element(s, g))); see(read(element(s, %s))) } else { unit };','i','j'),
'shadow':('if (i < len(s)) { see(read(element(s, i))); { let k = %s; see(read(element(s, k))) } } else { unit };','i','n'),
'subspan':('if (i <= len(s)) { let u = subspan(s, usize(0), i); if (j < len(%s)) { see(read(element(u, j))) } else { unit } } else { unit };','u','s'),
}
for k,(b,g,w) in LIKE.items(): S[f'like/{k}/ok']=prog(b%g); S[f'like/{k}/bad']=prog(b%w)
# くり返しが保つ関係。最初は成り立ちそうで、後の continue が壊す（本体は、関係を捨てて調べ直される）
N0='if (n <= len(s)) { unit } else { return unit; };'
def L2(uses,a,b,init='usize(0), p = usize(0)',after='',head=''): return N0+head+f' let e = loop (k = {init}) {{ if (k < n) {{ {uses} if (c) {{ continue(k + usize(1), {a}); }} else {{ continue(k + usize(1), {b}); }} }} else {{ break p; }} }};{after}'
Up='see(read(element(s, p)));'
for m,u in(('elem',Up),('elem-twice',Up+Up),('sub','use(k - p);'),('sub-elem','use(k - p); '+Up),('arm','if (c) { '+Up+' unit } else { '+Up+' unit };'),('add','use(p + usize(1));')):
    S[f'keep/{m}/ok']=prog(L2(u,'p','p + usize(1)')); 
    for w,b in(('plus2','p + usize(2)'),('other','j'),('n','n'),('k2','k + usize(2)')): S[f'keep/{m}/{w}/bad']=prog(L2(u,'p',b))
    S[f'keep/{m}/first-bad/bad']=prog(L2(u,'p + usize(2)','p')); S[f'keep/{m}/entry/bad']=prog(L2(u,'p','p',init='usize(0), p = j'))
    S[f'keep/{m}/good-then-bad/bad']=prog(L2(u,'p','p + usize(1)')+' '+L2(u,'p','p + usize(2)').replace(N0,'').replace('let e','let e2')); S[f'keep/{m}/bad-in-other-fn/bad']=prog(L2(u,'p','p + usize(1)'),fn('g',L2(u,'p','p + usize(2)')))
    S[f'keep/{m}/both-good/ok']=prog(L2(u,'p','p + usize(1)')+' '+L2(u,'p','p + usize(1)').replace(N0,'').replace('let e','let e2'))
for m,u,ok in(('result','use(n - e);',1),('result-elem','see(read(element(s, e)));',0)):
    S[f'keep/{m}/'+('ok' if ok else 'bad')]=prog(L2('','p','p + usize(1)',after=' '+u))
S['keep/result/bad']=prog(L2('','p','p + usize(2)',after=' use(n - e);')); S['keep/result-ask-first/bad']=prog(L2('use(k - p);','p','p + usize(1)',after=' use(n - e); use(e - n);'))
# 量：覚える量の上限と、捨てる順。問いを m 個ならべ、1つだけ守りを外す
for m in(20,):
    X=lambda bad: ' '.join((f'if (q{a} < len(s)) {{ see(read(element(s, q{a}))) }} else {{ unit }};' if a!=bad else f'see(read(element(s, q{a})));') for a in range(m))
    pre=' '.join(f'let q{a} = usize(read(element(t, usize({a%7}))));' for a in range(m)); g='if (usize(7) <= len(t)) { unit } else { return unit; }; '
    if 1:
        for bad in(0,1,m//2,m-1): S[f'many/{m}/{bad}/bad']=prog(g+pre+X(bad))
        S[f'many/{m}/ok']=prog(g+pre+X(-1))
        S['many/again/bad']=prog(g+pre+X(-1)+' see(read(element(s, q0)));'); S['many/again-last/bad']=prog(g+pre+X(-1)+f' see(read(element(s, q{m-1})));')
def chk(k,t,a=('--check',)):
    q=subprocess.run([k,*a,'/dev/stdin'],input=t,capture_output=True,text=True,timeout=120); e=q.stderr
    return ('OK' if q.returncode==0 else 'CRASH' if q.returncode<0 or 'INTERNAL' in e else e[e.find('[')+1:e.find(']')]),e
def emit(k,t):
    with tempfile.TemporaryDirectory() as d:
        q=subprocess.run([k,'--emit-c17-to',d+'/o.c','/dev/stdin'],input=t,capture_output=True,text=True,timeout=120)
        return re.sub(r'(?m)^.*(sha|SHA|hash|identity|Generated).*$','',open(d+'/o.c').read()) if q.returncode==0 else q.stderr
if __name__=='__main__':
    V='-v' in sys.argv; K=[a for a in sys.argv[1:] if a[0]!='-']
    if '--dump' in sys.argv: print(S[sys.argv[-1]]); sys.exit()
    if '--same' in sys.argv:
        d=0
        for n,t in S.items():
            a,b=[(chk(k,t),emit(k,t)) for k in K]
            if a!=b: d+=1; print('!!!',n,a[0],b[0],'' if a[1]==b[1] else 'C differs')
        print(len(S),'differences',d); sys.exit()
    for k in K:
        c=collections.Counter()
        for n,t in S.items():
            r=chk(k,t)[0]; ok=n.endswith('/ok'); c['ok' if ok else 'bad',r=='OK']+=1
            m='!!!' if r=='CRASH' or r=='OK' and not ok else ' x ' if ok and r!='OK' else '   '
            if V or m!='   ': print(m,n,r)
        print(k,len(S),dict(c))
