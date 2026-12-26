# 正しい例に関係のない比較を足した時、上限で断る版が受理を失うか。 python3 limitgood.py 古い 新しい
import sys,random
import limitsrc
c=lost=ok=0
for ch in(1,2,3,4,5,6):
    for n in(0,12,24,42):
        for end in('< len(s)','<= len(s)','< usize(9)'):
            for op in('read(element(s, i))','i + usize(1)','a1 - i','usize(9) - i'):
                for dead in(0,1):   # dead：答えに関係のない、成り立たない組を外側に足す
                    t=limitsrc.src(ch,n,op).replace(f'a{ch-1} < usize(1)' if ch>1 else 'zz',f'a{ch-1} {end}')
                    if ch==1: t=limitsrc.src(2,n,op).replace('a1 < usize(1)','a1 '+end)
                    if dead: t=t.replace('-> unit { if','-> unit { if (p < q) { if (q < r) { if (r < p) { if',1).replace('else { unit } }\nfn main','else { unit } } else { unit } } else { unit } } else { unit } }\nfn main',1)
                    a,b=(limitsrc.run(k,t) for k in sys.argv[1:3]); c+=1; ok+=a=='OK'
                    if a!=b: lost+=1; print(ch,n,end,op,dead,a,b)
print('計',c,'mainの受理',ok,'違い',lost)
