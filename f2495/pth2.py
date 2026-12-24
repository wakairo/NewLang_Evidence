# 経路ごとの検査が動く状態で、関数の中の片方の腕だけの確認が外へ漏れないか。
import pth; from pth import *
FNX=FN+"fn chk1(on: bool, i: usize) -> unit { if (on) { assert(i < usize(4)); unit } else { unit } }\nfn chk2(on: bool, i: usize) -> unit { if (on) { assert(i < usize(4)); unit } else { assert(i < usize(4)); unit } }\nfn body(on: bool, i: usize) -> u8 { CHK(on, i); let ar = Array<u8,4>{u8(1), u8(2), u8(3), u8(4)}; loan_read(ar) { |r| read(element(array_span(r), i)) } }\nfn seen(on: bool) -> unit { if (on) { unit } else { unit } }\n"
T2=T2.replace(EN,end('c')+EN)
C2={}
for n,c,i in (('callee-assert/ok','chk2',3),('callee-assert/bad','chk1',99)):
    C2[n]=prog(FNX.replace('CHK',c),W2+f"let g = body(false, usize({i}));\n"+T2,'abc')
    C2['after-'+n]=prog(FNX.replace('CHK',c),"let g = body(pick, usize(%d));\n"%(i if n.endswith('ok') else 99)+W2+T2,'abc')
# 呼ぶ前からある条件を、戻った後でもう一度見る
C2['same-bool/ok']=prog(FN+'fn seen(on: bool) -> unit { if (on) { unit } else { unit } }\n',(W2+"seen(pick);\nif (pick) { "+call('half','true')+"; "+call('cutif','true')+" } else { unit };\n"+T2),'abc').replace('CHK','chk2')
C2['same-bool/bad']=prog(FN+'fn seen(on: bool) -> unit { if (on) { unit } else { unit } }\n',(W2+"seen(pick);\nif (pick) { "+call('half','true')+" } else { "+call('cutif','true')+" };\n"+T2),'abc').replace('CHK','chk2')
if __name__=='__main__': go(C2)
