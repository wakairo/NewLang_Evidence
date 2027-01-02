"""chasetab36.py に足す軸（#2697、PR 2699）。替えた記録を ptr の名前で探すので、名前が合わない替え方をならべる。
別の仮引数や、選んだ ptr h（腕の中で着いた根を外へ出した物、2つの ptr から選んだ物）を通して替える。呼んだ先が、もう1段たどって替える。
呼ぶ側は同じ根を2つの仮引数へ渡す。正解は chasetab36.py と同じで、まねて動かす。
usage: aliastab36.py [-nN] newlangc…      aliastab36.py show 番号"""
import sys,collections,re,subprocess
from concurrent.futures import ThreadPoolExecutor
import chasetab36 as B
A=sys.argv[1:]; at=B.at; rs='{ let r = ref_from_ptr(read, %s, s); read(r@next) }'
H2='''fn h1l(x: ptr<N>, y: ptr<N>, S) -> unit { let m = { let r = ref_from_ptr(read, x, s); read(r@next) }; match m { None => { unit }, Some(n) => { hl(n, y, s) }, } }
fn h1k(x: ptr<N>, S) -> unit { let m = { let r = ref_from_ptr(read, x, s); read(r@next) }; match m { None => { unit }, Some(n) => { hk(n, s) }, } }
fn h2l(x: ptr<N>, y: ptr<N>, S) -> unit { hl(x, y, s) }
fn hcl(x: ptr<N>, y: ptr<N>, c: bool, S) -> unit { if (c) { hl(x, y, s) } else { unit } }
fn hrl(x: ptr<N>, y: ptr<N>, S) -> unit { hl(x, y, s); h1k(x, s) }
'''.replace('S)',B.S+')')
up=lambda pa:(pa[0],pa[1]+1)
CH=dict(B.CH)
CH.update({'呼んだ先で link を o へ':lambda pa:(at(*pa,lambda x:f'hl({x}, o, s); ','a'),[('link',pa,'o')]),
 '呼んだ先で1段先の link を o へ':lambda pa:(at(*pa,lambda x:f'h1l({x}, o, s); ','a'),[('link',up(pa),'o')]),
 '呼んだ先で1段先の link を p へ':lambda pa:(at(*pa,lambda x:f'h1l({x}, p, s); ','a'),[('link',up(pa),'p')]),
 '呼んだ先で1段先の数':lambda pa:(at(*pa,lambda x:f'h1k({x}, s); ','a'),[('num',up(pa),5)]),
 '2段の呼出しで link を o へ':lambda pa:(at(*pa,lambda x:f'h2l({x}, o, s); ','a'),[('link',pa,'o')]),
 '呼んだ先の腕で link を o へ':lambda pa:(at(*pa,lambda x:f'hcl({x}, o, c, s); ','a'),[('if',0,[('link',pa,'o')],[])]),
 '呼んだ先で替えて、またたどる':lambda pa:(at(*pa,lambda x:f'hrl({x}, o, s); ','a'),[('link',pa,'o'),('num',up(pa),5)])})
H={'':('',[]),
 '腕で着いた根か q':('let h = match '+rs%'q'+' { None => { q }, Some(n) => { n }, }; ',[('pick','h','q')]),
 '腕で着いた根か o':('let h = match '+rs%'q'+' { None => { o }, Some(n) => { n }, }; ',[('pick','h','o')]),
 'q か o':('let h = if (c) { q } else { o }; ',[('if',0,[('set','h','q')],[('set','h','o')])]),
 'q か p':('let h = if (e) { q } else { p }; ',[('if',1,[('set','h','q')],[('set','h','p')])])}
run0=B.run
def run(ops,S,E,c):
    for o in ops:
        if o[0]=='pick': E['h']=B.val(S,E,('q',1)) or E[o[2]]
        elif o[0]=='set': E['h']=E[o[2]]
        elif o[0]=='if': run(o[2] if c[o[1]] else o[3],S,E,c)
        elif o[0] in('num','link') and not(o[1][1]==0) and B.val(S,E,o[1]) is None: pass
        else: run0([o],S,E,c)
B.run=run
ARGS=[('x','x','z'),('x','y','y'),('y','x','x'),('x','y','x'),('z','y','x'),('x','y','z'),('x','x','x')]
L=[]; R=0
for cx in('まっすぐ','if の腕','else の腕','残りが早い return','くり返しの腕'):
  for ch in CH:
    for p1 in(('q',0),('q',1),('p',0),('o',0),('o',1),('h',0),('h',1)):
      a=B.ctx(cx,CH[ch](p1))
      for p2 in(('q',1),('q',2),('p',1),('o',1),('h',0),('h',1)):
        for hn in(list(H)[1:] if 'h' in(p1[0],p2[0]) else ['']):
          for po in B.PO:
            b=B.post(po,p2); ops=H[hn][1]+a[1]+b[1]
            f=B.T+B.H1+H2+f'fn f(p: ptr<N>, q: ptr<N>, o: ptr<N>, c: bool, e: bool, {B.S}) -> u8 {{ {H[hn][0]}{a[0]}{b[0]}}}\n'
            for st in('ふつう','読むだけ','終わっている','別の Domain'):
              for k in(0,1):
                R+=1; args=ARGS[(R*3+R//7+k)%7]; ini=B.INI[(R*7+R//5)%5]
                ob=('ret','x') if '読' in po else [('k','x'),('k','z'),('next','y'),('k','y')][(R+R//11)%4]
                if st=='終わっている' and (ob==('k','x') or any(i=='x' for i,_ in ini)): continue
                if st=='別の Domain' and any(i=='x' for i,_ in ini): continue
                L.append((cx,ch,f'{p1[0]}{p1[1]}→{p2[0]}{p2[1]}・{po}',st,''.join(args)+' '+hn,(f,ops,ini,args,st,ob)))
def full(x): f,ops,ini,args,st,ob=x[5]; return B.truth(ops,ini,args,st,ob),f+B.caller(ini,args,st,ob)
if A[0]=='show': x=L[int(A[1])]; t,s=full(x); print('#',t,*x[:5]); print(s); sys.exit()
n=int(A.pop(0)[2:]) if A[0][:2]=='-n' else 1
X=[(i,x,*full(x)) for i,x in list(enumerate(L))[::n]]; print(len(L),'本の中の',len(X),'本、悪',sum(z[2] for z in X)); base=None
def one(K,s): q=subprocess.run([K,'--check','/dev/stdin'],input=s,capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',q.stderr); return q.returncode,m and m[1]
for K in A:
    with ThreadPoolExecutor(4) as e: R=list(e.map(lambda z:one(K,z[3]),X))
    print(K,dict(collections.Counter(('悪' if z[2] else '良',m or '受理') for z,(r,m) in zip(X,R)).most_common(12)))
    if base: print('  最初の版より：失う良',sum(u[0]==0 and w[0]!=0 and not z[2] for z,u,w in zip(X,base,R)),'新しい良',sum(u[0]!=0 and w[0]==0 and not z[2] for z,u,w in zip(X,base,R)))
    base=base or R; h=[z for z,(r,m) in zip(X,R) if r==0 and z[2]]; print('  !!! 誤受理',len(h))
    for c in range(5):
        if h: print('    ',dict(collections.Counter(z[1][c] for z in h).most_common(12)))
    print('    ',[z[0] for z in h][:12])
