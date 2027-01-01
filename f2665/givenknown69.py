"""PR 2669：札が分かっている直和を、確保の match の両腕がそのまま返す。検査とCの生成が食い違うか。python3 givenknown69.py newlangc…"""
import sys,run,giveback69 as g
L=[]
for i,(k,pre) in {'入り':('Cabinet::Sealed(a)',''),'空':('Cabinet::Vacant','let o0 = shut(a); '),'分からない':('if (c) { Cabinet::Sealed(a) } else { let o0 = shut(a); Cabinet::Vacant }','')}.items():
  for j in('確保','if','if 中で確保','二重','くり返し'):
    for u in('閉じる','開く'):
      for f in(0,1):
        jo=g.JO[j]; h=''
        if f: h=f'fn mid(k1: Cabinet, c: bool, d: bool) -> Cabinet {{ {jo} }}\n'; jo='mid(k1, c, d)'
        L.append((f'{i} {j} {u} {"関数" if f else "その場"}',g.H+h+f'export(c) fn go(c: bool, d: bool) -> u8 {{ match open(u8(2)) {{ Vacant => {{ u8(0) }}, Sealed(a) => {{ {pre}let k1 = {k}; let k9 = {jo}; {g.US[u].replace("K","k9")} }}, }} }}\n'+g.TAIL))
if __name__=='__main__':
    for n,t in L:
        R=[run.run(k,t) for k in sys.argv[1:]]; print('食い違い' if (R[-1][0]==0)!=(R[-1][1]==0) else '同じ',n,[(r[0],r[1],r[2],r[3][:12]) for r in R])
