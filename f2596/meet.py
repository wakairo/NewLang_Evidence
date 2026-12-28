"""要約（#2596）：2つの引数が同じ場所を指す呼出し。要約は「別々」を前提に作るので、前提の照合が無いと、結果の関係が違ってしまう。
python3 meet.py newlangc      本体：pの中の葉に1、qの中の葉に2を書き、pの葉を読んで返す（別々なら1、同じなら2）
重なる組は「照合で断る」か、比べない。重ならない組は要約が使える（広く断り過ぎていないかも数える）。もう1つは、効果が呼ぶ側に無い時に前提を外すと見える形"""
import sys,json,subprocess,tempfile,collections
k=sys.argv[1]
D='struct W { a: u8, b: u8 }\nstruct X { w: W, u: W, k: u8 }\n'
# 場所：(型, 呼ぶ側での式, 葉の絶対の道の集合の作り方)
ROOTS={
'X':('X { w: W { a: u8(5), b: u8(5) }, u: W { a: u8(5), b: u8(5) }, k: u8(5) }',
 [('ref<write,X>','r',()),('ref<write,W>','r@w',('w',)),('ref<write,W>','r@u',('u',)),('ref<write,u8>','r@w@a',('w','a')),('ref<write,u8>','r@w@b',('w','b')),('ref<write,u8>','r@u@a',('u','a')),('ref<write,u8>','r@k',('k',))]),
'Array<u8,3>':('Array<u8,3>{u8(5), u8(5), u8(5)}',
 [('span<write,u8>','array_span(r)',()),('ref<write,u8>','element(array_span(r), usize(0))',(0,)),('ref<write,u8>','element(array_span(r), usize(2))',(2,))]),
'Array<W,2>':('Array<W,2>{i0, i1}',
 [('span<write,W>','array_span(r)',()),('ref<write,W>','element(array_span(r), usize(1))',(1,)),('ref<write,u8>','element(array_span(r), usize(0))@a',(0,'a')),('ref<write,u8>','element(array_span(r), usize(1))@b',(1,'b'))]),
}
F={'X':[('w','W'),('u','W'),('k','u8')],'W':[('a','u8'),('b','u8')]}
def leaves(t):     # 引数の中の葉：（道, 仮引数xからの式, 前の確かめ）
    if t=='u8': return [((),'{x}','')]
    if t in F: return [((n,)+p,e.replace('{x}','{x}@'+n),g) for n,u in F[t] for p,e,g in leaves(u)]
def inside(ty):
    kind,t=ty.split('<',1); t=t[:-1].split(',',1)[1]
    if kind=='ref': return leaves(t)
    out=[]
    for i in range(3 if t=='u8' else 2):
        for p,e,_ in leaves(t): out.append(((i,)+p,('E%d{x}'%i)+e.replace('{x}',''),f'usize({i}) < len({{x}})'))
    return out
N=[0]
def chain(e):      # a@b@c は書けないので、1段ずつ let にする
    a=e.split('@'); s=''; c=a[0]
    for f in a[1:]: N[0]+=1; s+=f'let y{N[0]} = {c}@{f}; '; c=f'y{N[0]}'
    return s,c
def at(e,x):
    s,v=raw(e,x); t,c=chain(v); return s+t,c
def raw(e,x):       # 式にし、要る let を返す
    if e.startswith('E'): i=e[1]; rest=e[2:].replace('{x}','',1); return f'let {x}e = element({x}, usize({i})); ',f'{x}e{rest}'
    return '',e.replace('{x}',x)
def prog(root,init,P,Q,lp,lq,ro):
    lets=[];
    (pp,pe,pg),(qp,qe,qg)=lp,lq
    lp_,p=at(pe,'p'); lq_,q=at(qe,'q')
    g=' && '.join(x for x in(pg.replace('{x}','p'),qg.replace('{x}','q')) if x) or 'true == true'
    core=(f'store({p}, u8(1)); store({q}, u8(2)); read({p})' if not ro else f'let o = read({q}); store({p}, u8(1)); if (read({q}) == o) {{ u8(1) }} else {{ u8(1) }}')
    f=f'fn f(p: {P[0]}, q: {Q[0]}) -> u8 {{ if ({g}) {{ {lp_}{lq_}{core} }} else {{ u8(1) }} }}\n'.replace('if (true == true) { ','').replace(' } else { u8(1) } }\n',' }\n' if g=='true == true' else ' } else { u8(1) } }\n')
    (x1,y1),(x2,y2)=chain(P[1]),chain(Q[1])
    pre='let i0 = W { a: u8(5), b: u8(5) }; let i1 = W { a: u8(5), b: u8(5) }; ' if 'i0' in init else ''
    return D+f+f'fn main() -> unit {{ {pre}let v = {init}; loan_write(v) {{ |r| {x1}{x2}let z = f({y1}, {y2}); unit }} }}\n'
C=collections.Counter(); bad=0
for root,(init,PL) in ROOTS.items():
    for P in PL:
        for Q in PL:
            for lp in inside(P[0]):
                for lq in inside(Q[0]):
                    a,b=P[2]+lp[0],Q[2]+lq[0]
                    t=prog(root,init,P,Q,lp,lq,0)
                    with tempfile.NamedTemporaryFile('w',suffix='.nl') as h:
                        h.write(t); h.flush(); q=subprocess.run([k,'--audit-summaries',h.name],capture_output=True,text=True)
                    n=min(len(P[2]),len(Q[2])); over=P[2][:n]==Q[2][:n]; same=over and P[0]==Q[0] and P[0].startswith('span'); L=q.stdout.splitlines()
                    if not L: C['書き出せない '+q.stderr[q.stderr.find('['):][:60]]+=1; bad=bad or t; continue
                    z=json.loads(L[-1]); fc=[json.loads(x) for x in L if x.startswith('{"call":"f"')]; w=sum(z['wrong'].values())+sum(z['denied'].values())
                    kind='同じ型の範囲どうし（定義が重なる物として検査する）' if same else '重なる' if over else '別'
                    C[kind,'!!! 外れ' if w else '比べた' if any(not x['skipped'] for x in fc) else '照合で断る' if z['refused'] else '元の検査が断る '+q.stderr[q.stderr.find('['):][:50]]+=1
                    if '-v' in sys.argv and over and any(not x['skipped'] for x in fc): print(P,Q,lp[0],lq[0])
print(dict(C)); print('外れ',sum(v for x,v in C.items() if '!!!' in str(x)),'照合の漏れ',C['重なる','比べた'],'断り過ぎ',C['別','照合で断る'])
if bad: print(bad)
