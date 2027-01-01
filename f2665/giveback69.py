"""PR 2669 の given_back：合流の前からある同じ直和を、全部の腕がそのまま返す形。作り方×条件×合流の形×使い方。python3 giveback69.py newlangc…"""
import sys,run,collections
from concurrent.futures import ThreadPoolExecutor
from wide69 import *
import wide69 as w
H=w.prog(91020000051,False)[0]; H=H[:H.index('export(c)')]; TAIL=w.prog(91020000051,False)[0]; TAIL=TAIL[TAIL.index('export(c)'):].split('\n',1)[1]
RE='let Claim { root: r0, room: m0, rule: u0 } = a; '
MK={'作り直す':RE+'let e0 = loan_exclusive_read(u0) { |w| destroy(r0, w) }; let n0 = loan_read(u0) { |s| initialize(e0, Letter { seal: u8(3) }, s) }; Cabinet::Sealed(Claim { root: n0, room: m0, rule: u0 })',
'書き換え':RE+'loan_read(u0) { |s| let w = ref_from_ptr(write, r0, s); store(w@seal, u8(3)) }; Cabinet::Sealed(Claim { root: r0, room: m0, rule: u0 })','そのまま':'Cabinet::Sealed(a)'}
JO={'確保':'match open(u8(2)) { Vacant => { k1 }, Sealed(z) => { let o1 = shut(z); k1 }, }','if':'if (d) { k1 } else { k1 }','if 中で確保':'if (d) { match open(u8(2)) { Vacant => { k1 }, Sealed(z) => { let o1 = shut(z); k1 }, } } else { k1 }','二重':'{ let k2 = if (d) { k1 } else { k1 }; if (c) { k2 } else { k2 } }',
'開いて戻す':'if (d) { match k1 { Vacant => { Cabinet::Vacant }, Sealed(z) => { Cabinet::Sealed(z) }, } } else { k1 }','くり返し':'loop (l = k1, i = u8(0)) { if (i < u8(2)) { let n = if (d) { l } else { l }; continue(n, i + u8(1)); } else { break l; } }',
'悪 片方で閉じる':'if (d) { let o1 = close(k1); k1 } else { k1 }','悪 片方で漏らす':'if (d) { Cabinet::Vacant } else { k1 }','悪 先に閉じる':'{ let o1 = close(k1); if (d) { k1 } else { k1 } }'}
US={'閉じる':'close(K)','開く':'match K { Vacant => { u8(1) }, Sealed(y) => { let v = shut(y); v }, }','悪 2回閉じる':'{ let o2 = close(K); close(K) }','悪 閉じない':'u8(1)'}
L=[]
for cn in('c','true','false'):
  for m,mk in MK.items():
    for s in('中身あり→空','空→中身あり'):
      a,b='{ '+mk+' }','{ let o0 = shut(a); Cabinet::Vacant }'
      if s[0]=='空': a,b=b,a
      for j,jo in JO.items():
        for u,us in US.items():
          t=H+f'export(c) fn go(c: bool, d: bool) -> u8 {{ match open(u8(2)) {{ Vacant => {{ u8(0) }}, Sealed(a) => {{ let k1 = if ({cn}) {a} else {b}; let k9 = {jo}; {us.replace("K","k9")} }}, }} }}\n'+TAIL
          L.append((f'{cn} {m} {s} {j} {u}','悪' if '悪' in j+u else '良',t))
if __name__=='__main__':
    ks=sys.argv[1:]
    with ThreadPoolExecutor(4) as p: R=list(p.map(lambda x:[run.run(k,x[2]) for k in ks],L))
    for i,k in enumerate(ks):
        c=collections.Counter(); ex=collections.defaultdict(list)
        for (n,lb,_),r in zip(L,R):
            q=r[i]; c[lb+('受理' if q[0]==0 else '断る')]+=1
            if q[0]==0 and lb=='悪': ex['!!! 誤受理か確かめる '+q[3][:20]].append(n)
            if (q[0]==0)!=(q[1]==0): ex['食い違い'].append(n)
            if q[0]==0 and q[3] not in('動いた',''): ex['!!! '+q[3][:50]].append(n)
            if q[0] and lb=='良': ex['良 '+q[2]].append(n)
            if i and r[0][0]==0 and q[0]: ex['失う '+lb+q[2]].append(n)
        print(k,len(L),dict(c))
        for a,b in sorted(ex.items()): print('  ',a,len(b),b[:5])
