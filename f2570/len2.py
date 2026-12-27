# len(A) を比べた後に len(B) を使う組の総当たり（PR 2566 の C13）。A、B の作り方×比べ方×使い方×場所。答えは interp.py。
#   python3 len2.py newlangc…
import re,sys,itertools,collections
from concurrent.futures import ProcessPoolExecutor
from interp import M
from rangerand import chk
PRE='if (usize(1) <= len(s)) { unit } else { return usize(0); }; let l0 = len(s); let a = s; let w = subspan(s, usize(0), len(s)); let u = subspan(s, usize(1), len(s) - usize(1)); let p = subspan(s, usize(1), usize(0)); let j = if (c) { s } else { t }; let jj = if (c) { s } else { a }; let ju = if (c) { u } else { s }; let kk = if (n < usize(3)) { u } else { u }; '
A=['s','a','w','u','p','j','jj','ju','kk','t']
G={'<':('len(%s) < usize(4)','then'),'>=':('usize(4) <= len(%s)','else'),'==':('len(%s) == usize(3)','then'),'n':('let h = len(%s); h < usize(4)','name')}
U={'mul':'let r = len(%s) * usize(6148914691236517205); r','sub':'let r = usize(3) - len(%s); r','sh':'let r = u8(1) << len(%s); usize(r)','add':'let r = len(%s) + usize(18446744073709551612); r'}
def progs():
    for a,b,(gn,(g,arm)),(un,use),pl in itertools.product(A,A,G.items(),U.items(),('直','loop','loopで変わる','早い戻り')):
        us=use%b
        if un=='sh' : us=us.replace('u8(1)','u8(1)')
        if pl=='loopで変わる':
            if b!='j': continue
            # 1周目で確かめた長さを、差し替えた後に使う
            t=f'let r9 = loop (i = usize(0), q = {a}, o = true) {{ if (o) {{ if (len(q) < usize(4)) {{ continue(i, {("s","t","u")[len(un)%3]}, false); }} else {{ return usize(1); }} }} else {{ {(use%"q").rsplit("; ",1)[0]}; break i; }} }}; r9'
        else:
            if arm=='name': h,c=(g%a).split('; '); pre=h+'; '; arm2='then'
            else: pre='';c=g%a; arm2=arm
            if pl=='早い戻り': t=pre+(f'if ({c}) {{ unit }} else {{ return usize(1); }}; ' if arm2=='then' else f'if ({c}) {{ return usize(1); }} else {{ unit }}; ')+us
            else:
                t=pre+(f'if ({c}) {{ {us} }} else {{ usize(0) }}' if arm2=='then' else f'if ({c}) {{ usize(0) }} else {{ {us} }}')
                if pl=='loop': t=f'loop (i = usize(0)) {{ if (i < usize(2)) {{ let y = {{ {t} }}; continue(i + usize(1)); }} else {{ break i; }} }}'
        need=set(re.findall(r'\b[a-z]\w?\b',a+' '+b+' '+t)); L=PRE.split('; '); 
        if 'jj' in need: need.add('a')
        if 'ju' in need or 'kk' in need: need.add('u')
        L=[x for x in L[:-1] if not x.startswith('let ') or x.split()[1] in need]
        yield (a,b,gn,un,pl),f'fn f(s: span<read,u8>, t: span<read,u8>, n: usize, c: bool) -> usize {{ {"; ".join(L)}; {t} }}\n'
def one(x):
    n,t,K=x; m=M(t); bad=None
    for s,u,k,c in itertools.product(range(6),range(6),(0,5),(False,True)):
        v=m.run('f',[[(1,'u8')]*s,[(1,'u8')]*u,(k,'usize'),c])
        if v[0]=='危険': bad=(s,u,k,c,v[1]); break
    return n,bad,[chk(k,t+'fn main() -> unit { unit }\n')[0] for k in K]
if __name__=='__main__':
    K=sys.argv[1:]; C=[collections.Counter() for _ in K]; X=[]
    with ProcessPoolExecutor(4) as ex:
        for n,bad,r in ex.map(one,((n,t,K) for n,t in progs()),chunksize=16):
            for i,x in enumerate(r):
                C[i]['危険' if bad else '安全','受理' if x=='OK' else x]+=1
                if x=='OK' and bad: print('!!!',K[i].split('/')[-1],n,bad)
            if r[0]=='OK' and r[-1]!='OK': print('後退',n,r)
    for k,c in zip(K,C): print(k,dict(c))
