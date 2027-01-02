"""一覧（#2687）の残りの行：「初期化ずみの byte」と「Storage の大きさ」が、Storage の持ち主の合流・くり返し・関数・組を渡った後に、片方の道だけの事実として残らないか。
byte 0 を、A=両方の道で書く（良）、B=片方だけ書く、C=もう片方だけ書く（悪）。usage: stor35.py newlangc…"""
import sys,subprocess,re,collections
from concurrent.futures import ThreadPoolExecutor
T='struct C { v: u32 }\nstruct S { r: Storage, a: Allocation }\nsum E { L(S), R(S) }\n'
ID='fn id(s: S) -> S { s }\n'; EA='fn early(s: S, z: S, c: bool) -> S { if (c) { let S { r, a } = z; deallocate(a, r); return s; } else { unit }; let S { r, a } = s; deallocate(a, r); z }\n'
WR=lambda r:f'loan_read({r}) {{ |s| storage_write_byte(s, usize(0), byte(u8(3))); unit }}; '
RD=lambda r:f'let v = loan_read({r}) {{ |s| let b = storage_read_byte(s, usize(0)); u8(b) }}; '
DS=lambda s,n:f'let S {{ r: r{n}, a: a{n} }} = {s}; '
END=lambda n:f'deallocate(a{n}, r{n}); '
# x, y の2つの持ち主。wx, wy：byte 0 を書いたか
P={
 'if で選ぶ':('let k = if (c) { '+END('y')+'S { r: rx, a: ax } } else { '+END('x')+'S { r: ry, a: ay } }; '),
 'match で選ぶ':('let k = match if (c) { Option<u8>::None } else { Option<u8>::Some(u8(1)) } { None => { '+END('y')+'S { r: rx, a: ax } }, Some(q) => { '+END('x')+'S { r: ry, a: ay } }, }; '),
 '直和に入れて出す':('let e = if (c) { '+END('y')+'E::L(S { r: rx, a: ax }) } else { '+END('x')+'E::R(S { r: ry, a: ay }) }; let k = match e { L(s) => { s }, R(s) => { s }, }; '),
 '早い return の関数':('let k = early(S { r: rx, a: ax }, S { r: ry, a: ay }, c); '),
 '2つの break':('let k = loop (s = S { r: rx, a: ax }, z = S { r: ry, a: ay }, i = u8(0)) { if (c) { let S { r, a } = z; deallocate(a, r); break s; } else { let S { r, a } = s; deallocate(a, r); break z; } }; '),
 'くり返しで取り替える':('let k = loop (s = S { r: rx, a: ax }, z = Option<S>::Some(S { r: ry, a: ay })) { match z { None => { break s; }, Some(n) => { if (c) { let S { r, a } = n; deallocate(a, r); continue(s, Option<S>::None); } else { let S { r, a } = s; deallocate(a, r); continue(n, Option<S>::None); } }, } }; '),
 '関数を通す':('let j = if (c) { '+END('y')+'S { r: rx, a: ax } } else { '+END('x')+'S { r: ry, a: ay } }; let k = id(j); '),
}
Q={ # 1つの持ち主で、書く所だけが道で違う（wx は腕の中で書く）
 '腕の中で書く':('let k = if (c) { @1 S { r: rx, a: ax } } else { @2 S { r: rx, a: ax } }; '),
 '腕の中で書く（unit）':('if (c) { @1 unit } else { @2 unit }; let k = S { r: rx, a: ax }; '),
 'くり返しの continue と break':('let k = loop (s = S { r: rx, a: ax }, i = u8(0)) { if (i < u8(1)) { let S { r, a } = s; @3 continue(S { r: r, a: a }, i + u8(1)); } else { let S { r, a } = s; @4 break S { r: r, a: a }; } }; '),
}
def al(n,clean): return f'match try_allocate_one<C>() {{ None => {{ {clean}u8(0) }}, Some(g{n}) => {{ let OneBacking {{ allocation: a{n}, raw: r{n} }} = g{n}; '
def prog(b): return T+(ID if 'id(j)' in b else '')+(EA if 'early(' in b else '')+f'export(c) fn go(c: bool) -> u8 {{ {b} }}\nfn main() -> unit {{ unit }}\n'
L=[]
for w in('両方','xだけ','yだけ','無し'):
    wx,wy=w in('両方','xだけ'),w in('両方','yだけ')
    for nm,b in P.items(): L.append(('良' if w=='両方' else '悪',nm,w,prog(al('x','')+(WR('rx') if wx else '')+al('y','deallocate(ax, rx); ')+(WR('ry') if wy else '')+b+DS('k','k')+RD('rk')+END('k')+'v }, } }, }')))
    for nm,b in Q.items():
        ok=w=='両方' or ('continue' in nm and wy); b=b.replace('@1',WR('rx') if wx else '').replace('@2',WR('rx') if wy else '').replace('@3',WR('r') if wx else '').replace('@4',WR('r') if wy else '')
        L.append(('良' if ok else ('良' if 'continue' in nm and wx else '悪'),nm,w,prog(al('x','')+b+DS('k','k')+RD('rk')+END('k')+'v }, }')))
if __name__=='__main__':
    for K in sys.argv[1:]:
        def one(x): q=subprocess.run([K,'--check','/dev/stdin'],input=x[3],capture_output=True,text=True); return x,q.returncode,q.stderr.split('\n')[0][11:150]
        with ThreadPoolExecutor(4) as e: Z=list(e.map(one,L))
        print(K,len(L),dict(collections.Counter((x[0],'受理' if not r else '断る') for x,r,m in Z)))
        for x,r,m in Z: print('!!!' if x[0]=='悪' and not r else '   ',x[0],x[1],x[2],m or '受理')
