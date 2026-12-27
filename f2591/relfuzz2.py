# relfuzz.py の2組目。関数の複数の出口、呼ぶ側の事実、2回の呼出し、くり返しの入れ子。PR 2593（aea0840e）の差分を読んでから書いた
# 使い方は relfuzz.py と同じ
import relfuzz as F
from relfuzz import *
j,p,q,u,z,e=map(V,'j p q u z e'.split()); L=LEN; lt=lambda a,b:B('<',a,b); le=lambda a,b:B('<=',a,b); add=lambda a,b:B('+',a,b); sub=lambda a,b:B('-',a,b); two=K(2)
FIND=[loop([('i',zero)],lt(i,L),[['let','v',G(i)],['if',B('==',V('v'),n),[['ret',i]],[]]],[add(i,one)],'r',i),['ret',r]]
FROM=[loop([('i',n),('c',zero)],lt(i,L),[],[add(i,one),add(c,one)],'r',c),['ret',r]]
SKIP=[loop([('i',n)],lt(i,L),[['let','v',G(i)],['if',B('==',V('v'),K(3)),[['ret',i]],[]]],[add(i,one)],'r',i),['ret',r]]
F.BASE=N={
'途中で戻る探索':([['call','k',[n]],['if',lt(k,L),[['let','v',G(k)]],[]],['let','m',sub(L,k)],['ret',add(m,k)]],FIND),
'小さい方':([['call','k',[w]],['let','m',sub(L,k)],['if',lt(zero,m),[['put',k,one]],[]],['ret',add(k,m)]],[['if',lt(n,L),[['ret',n]],[]],['ret',L]]),
'呼ぶ側の条件':([['if',le(w,L),[['call','k',[w]],['let','m',add(w,k)],['if',lt(zero,k),[['let','v',G(sub(m,one))]],[]],['ret',sub(L,m)]],[]],['ret',zero]],FROM),
'2回呼ぶ':([['call','k',[zero]],['call','m',[k]],['let','a',sub(m,k)],['if',lt(m,L),[['let','v',G(add(k,a))]],[]],['ret',a]],SKIP),
'2回目が悪くなりうる':([['if',le(w,L),[],[['ret',zero]]],['call','k',[w]],['let','a',sub(k,w)],['call','m',[h]],['if',le(h,L),[['ret',sub(m,h)]],[]],['ret',a]],SKIP),
'入れ子の区切り':([loop([('i',zero),('c',zero)],lt(i,L),[loop([('j',i)],lt(j,L),[],[['+',j,G(j)] if False else add(j,one)],'z',j),['let','u',sub(z,i)],['sel','e',lt(z,L),add(z,one),z]],[e,add(c,one)],'r',c),['ret',r]],None),
'入れ子で外の関係':([loop([('i',zero),('c',zero)],lt(i,L),[['let','v',G(i)],loop([('j',c)],lt(zero,j),[['let','u',G(sub(j,one))]],[sub(j,one)],'z',j),['put',c,V('v')],['sel','q',lt(V('v'),n),add(c,one),c]],[add(i,one),q],'r',c),['ret',sub(L,r)]],None),
'輪を回る':([['if',B('==',L,zero),[['ret',zero]],[]],['let','a',B('%',n,L)],loop([('i',zero),('p',a)],lt(i,w),[['put',p,one],['let','q',add(p,one)],['sel','u',B('==',q,L),zero,q]],[add(i,one),u],'r',p),['let','v',G(r)],['ret',r]],None),
'約数':([['if',B('==',n,zero),[['ret',zero]],[]],loop([('a',w),('b',n)],B('!=',b,zero),[['let','m',B('%',a,b)]],[b,m],'r',a),['ret',B('/',h,n)]],None),
'割る数の下限':([['if',lt(n,two),[['ret',zero]],[]],['let','a',B('/',w,n)],['let','b',B('*',a,two)],['let','m',B('/',L,n)],['if',lt(m,L),[['let','v',G(m)]],[]],['ret',add(m,m)]],None),
'2つの範囲を混ぜる':([['if',le(w,L),[],[['ret',zero]]],loop([('i',zero),('j',w),('c',zero)],lt(c,L),[['if',lt(i,w),[['let','v',G(i)]],[]],['sel','p',lt(i,w),add(i,one),i],['sel','q',lt(i,w),j,add(j,one)],['if',lt(j,L),[['let','v',G(j)]],[]]],[p,q,add(c,one)],'r',i),['ret',sub(w,r)]],None),
'残りの数':([['if',le(w,L),[],[['ret',zero]]],loop([('i',w),('m',sub(L,w))],lt(zero,m),[['let','v',G(i)]],[add(i,one),sub(m,one)],'r',i),['ret',sub(L,r)]],None),
'格子の大きさ':([['if',lt(zero,w),[],[['ret',zero]]],['let','m',B('/',L,w)],loop([('y',zero),('c',zero)],lt(y,m),[loop([('x',zero)],lt(x,w),[['put',add(B('*',y,w),x),one]],[add(x,one)],'z',x),['let','a',add(B('*',y,w),w)],['let','b',sub(L,a)]],[add(y,one),b],'r',c),['ret',r]],None),
'挿入':([loop([('i',one),('c',zero)],lt(i,L),[['let','v',G(i)],loop([('j',i)],lt(zero,j),[['let','u',G(sub(j,one))],['put',j,u]],[sub(j,one)],'z',j),['put',z,V('v')]],[add(i,one),z],'r',c),['ret',r]],None),
'山':([loop([('i',zero)],lt(i,B('/',L,two)),[['let','a',add(B('*',i,two),one)],['let','v',G(a)],['if',lt(add(a,one),L),[['let','u',G(add(a,one))]],[]]],[add(i,one)],'r',i),['ret',r]],None),
}
if __name__=='__main__': F.main()
