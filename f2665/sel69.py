"""PR 2669 の新しい道への負例と対照：1人のまま戻す道、直和で運ぶ道、match の合流、余分な欄、重ねた選択。python3 sel69.py newlangc…"""
import sys,collections
from concurrent.futures import ThreadPoolExecutor
import run
from chosen import OWN,COMMON
from told33 import idx,SAFE,two
import lift33 as l
from lift33 import WR,OP,BK,LN,n2,CR,HB,RD
L=[]
def o(name,ok,body,more='',dec=OWN): L.append((name,ok,dec+COMMON+more+f'export(c) fn go(c: bool, d: bool) -> u8 {{ {two(body)} }}\nfn main() -> unit {{ unit }}\n'))
SH=lambda v,k='b': f'let q{k} = shut({k}); '
ENDA='let q9 = shut(b); '
UN=lambda yes,no='u8(0)': 'let o = match k { Vacant => { '+no+' }, Sealed(z) => { '+yes+' }, }; '
CHG=lambda v,x='a': OP(x)+WR(v)+BK
# 1. 1人だけが候補：直和で運ぶ
o('一人 直和','良',ENDA+'let k = if (c) { Cabinet::Sealed(a) } else { let q1 = shut(a); Cabinet::Vacant }; '+UN('shut(z)')+idx('o'))
o('一人 直和 空の時に終え忘れ','悪',ENDA+'let k = if (c) { Cabinet::Sealed(a) } else { Cabinet::Vacant }; '+UN('shut(z)')+idx('o'))
o('一人 直和 受けて終え忘れ','悪',ENDA+'let k = if (c) { Cabinet::Sealed(a) } else { let q1 = shut(a); Cabinet::Vacant }; '+UN('u8(1)')+idx('o'))
o('一人 直和 両方の腕で同じ人','良',ENDA+'let k = if (c) { Cabinet::Sealed(a) } else { Cabinet::Sealed(a) }; '+UN('shut(z)')+idx('o'))
o('一人 直和 片方だけ範囲外に変える','悪',ENDA+'let k = if (c) { Cabinet::Sealed(a) } else { Cabinet::Sealed({ '+CHG(200)+' }) }; '+UN('shut(z)')+idx('o'))
o('一人 直和 変えて渡す 範囲外','悪',ENDA+'let k = if (c) { '+OP('a')+WR(200)+'Cabinet::Sealed('+BK+') } else { let q1 = shut(a); Cabinet::Vacant }; '+UN('shut(z)')+idx('o'))
o('一人 直和 変えて渡す 範囲の中','良',ENDA+'let k = if (c) { '+OP('a')+WR(1)+'Cabinet::Sealed('+BK+') } else { let q1 = shut(a); Cabinet::Vacant }; '+UN('shut(z)')+idx('o'))
o('一人 直和 変えて渡し、もう一度 a を終える','悪',ENDA+'let k = if (c) { '+OP('a')+WR(1)+'Cabinet::Sealed('+BK+') } else { let q1 = shut(a); Cabinet::Vacant }; '+UN('shut(z)')+'let y = shut(a); '+idx('o'))
# 選ぶ前の写し
SP='let Claim { root: ar, room: ao, rule: ad } = a; let h = ar; let a1 = Claim { root: ar, room: ao, rule: ad }; '
TK='let Claim { root: kr, room: ko, rule: kd } = %s; '; PUT='shut(Claim { root: kr, room: ko, rule: kd })'
def cp(name,ok,sel,act): o(name,ok,ENDA+SP+sel+TK%'k'+act)
SAME='let k = if (c) { a1 } else { a1 }; '
cp('写し 同じ人のまま読む','良',SAME,RD('h','kd')+'let z = '+PUT+'; '+idx('o'))
cp('写し 同じ人のまま書いて読む','悪',SAME,'loan_read(kd) { |s| let w = ref_from_ptr(write, h, s); store(w@seal, u8(200)) }; '+RD('kr','kd')+'let z = '+PUT+'; '+idx('o'))
cp('写し 同じ人を終えた後に読む','悪',SAME,'let z = '+PUT+'; let t9 = lifetime_domain(); '+RD('h','t9')+'finalize_domain(t9); '+idx('o'))
o('写し 直和の中で読む','良',ENDA+SP+'let k = if (c) { Cabinet::Sealed(a1) } else { let q1 = shut(a1); Cabinet::Vacant }; '+UN(TK%'z'+RD('h','kd')+'let y = '+PUT+'; o').replace('let o = match','let v = match')+idx('v'))
o('写し 直和の中で範囲外を書く','悪',ENDA+SP+'let k = if (c) { Cabinet::Sealed(a1) } else { let q1 = shut(a1); Cabinet::Vacant }; '+UN(TK%'z'+'loan_read(kd) { |s| let w = ref_from_ptr(write, h, s); store(w@seal, u8(200)) }; '+PUT)+idx('o'))
o('写し 別の人と選んだ後に読む','悪',SP+'let k = if (c) { '+SH(0)+'a1 } else { let q1 = shut(a1); b }; '+TK%'k'+RD('h','kd')+'let z = '+PUT+'; '+idx('o'))
# 2. 直和の、持ち主の無い方の中身
CB='sum Box { Gone(u8), Kept(Claim), Lost }\n'
UB='let o = match k { Gone(v) => { v }, Kept(z) => { shut(z) }, Lost => { u8(0) }, }; '
def bx(name,ok,x,y,pre=ENDA): o(name,ok,pre+'let k = if (c) { '+x+' } else { '+y+' }; '+UB+idx('o'),CB)
EA='let q1 = shut(a); '
bx('中身つき 範囲の中','良','Box::Kept(a)',EA+'Box::Gone(u8(3))'); bx('中身つき 範囲外','悪','Box::Kept(a)',EA+'Box::Gone(u8(200))')
bx('中身つき 両方とも無い 範囲外','悪',EA+'Box::Gone(u8(1))',EA+'Box::Gone(u8(200))'); bx('中身つき 両方とも無い','良',EA+'Box::Gone(u8(1))',EA+'Box::Gone(u8(3))')
bx('中身つき 無い方2つ','良',EA+'Box::Gone(u8(1))',EA+'Box::Lost'); bx('中身つき 二人','良',SH(0)+'Box::Kept(a)',EA+'Box::Kept(b)',''); bx('中身つき 二人 片方を終えない','悪','Box::Kept(a)',EA+'Box::Kept(b)','')
IN=lambda v: 'if (d) { Box::Gone(u8(%s)) } else { Box::Lost }'%v
bx('中身つき 入れ子','良','Box::Kept(a)',EA+IN(3)); bx('中身つき 入れ子 範囲外','悪','Box::Kept(a)',EA+IN(200))
o('中身つき 来ない札と言い張る','悪',ENDA+'let k = if (c) { Box::Kept(a) } else { '+EA+IN(3)+' }; let o = match k { Gone(v) => { u8(200) }, Kept(z) => { shut(z) }, Lost => { u8(0) }, }; '+idx('o'),CB)
# 3. match の合流
MT=lambda yes,no='Cabinet::Vacant': 'let m = match k { Vacant => { '+no+' }, Sealed(z) => { '+yes+' }, }; let o = match m { Vacant => { u8(0) }, Sealed(y) => { shut(y) }, }; '
KA='let k = if (c) { Cabinet::Sealed(a) } else { let q1 = shut(a); Cabinet::Vacant }; '
def mt(name,ok,yes,no='Cabinet::Vacant',pre=ENDA+KA,post=''): o(name,ok,pre+MT(yes,no)+post+idx('o'))
mt('match そのまま','良','Cabinet::Sealed(z)'); mt('match 中で終えて空','良','let q = shut(z); Cabinet::Vacant'); mt('match 終えずに空','悪','Cabinet::Vacant')
mt('match 範囲外に変える','悪',OP('z')+WR(200)+'Cabinet::Sealed('+BK+')'); mt('match 範囲の中に変える','良',OP('z')+WR(1)+'Cabinet::Sealed('+BK+')')
mt('match 空の腕で別の人','悪','Cabinet::Sealed(z)','Cabinet::Sealed(b)',pre=KA); mt('match 空の腕で別の人 両方終える','良','let qb = shut(b); Cabinet::Sealed(z)','Cabinet::Sealed(b)',pre=KA)
mt('match 空の腕で別の人 範囲外','悪','let qb = shut(b); Cabinet::Sealed(z)',CHG(200,'b').replace(BK,'Cabinet::Sealed('+BK+')'),pre=KA)
mt('match 作り直して渡す 前の根','悪',OP('z')+l.RI%1+'Cabinet::Sealed(Claim { root: root, room: room, rule: rule })'); mt('match 作り直して渡す 範囲外','悪',OP('z')+l.RI%200+'Cabinet::Sealed(Claim { root: n2, room: room, rule: rule })'); mt('match 作り直して渡す','良',OP('z')+l.RI%1+'Cabinet::Sealed(Claim { root: n2, room: room, rule: rule })')
mt('match 条件つきで終える','良','if (d) { let q = shut(z); Cabinet::Vacant } else { Cabinet::Sealed(z) }'); mt('match 条件つきで終えない','悪','if (d) { Cabinet::Vacant } else { Cabinet::Sealed(z) }')
o('match 外の値を片方だけ範囲外に','悪',ENDA+'let x = u8(1); '+KA+MT('loan_write(x) { |w| store(w, u8(200)) }; Cabinet::Sealed(z)').replace('let o =','let e =')+'let o = loan_read(x) { |r| read(r) }; '+idx('o'))
o('match 二人から選んだ物','良','let k = if (c) { '+SH(0)+'Cabinet::Sealed(a) } else { let q1 = shut(a); Cabinet::Sealed(b) }; '+MT('Cabinet::Sealed(z)')+idx('o'))
o('match 二人から選んだ物 範囲外','悪','let k = if (c) { '+SH(0)+'Cabinet::Sealed(a) } else { let q1 = shut(a); Cabinet::Sealed(b) }; '+MT(OP('z')+WR(200)+'Cabinet::Sealed('+BK+')')+idx('o'))
FN='fn step(k: Cabinet) -> Cabinet { match k { Vacant => { Cabinet::Vacant }, Sealed(z) => { %s }, } }\n'
for n,ok,y in (('そのまま','良','Cabinet::Sealed(z)'),('範囲外','悪',OP('z')+WR(200)+'Cabinet::Sealed('+BK+')'),('漏れ','悪','Cabinet::Vacant'),('終える','良','let q = shut(z); Cabinet::Vacant')):
    o('match 関数 '+n,ok,ENDA+KA+'let m = step(k); let o = close(m); '+idx('o'),FN%y)
# 4. 持ち主に余分な欄
TG=OWN.replace('rule: LifetimeDomain }','rule: LifetimeDomain, tag: u8 }').replace('let Claim { root, room, rule } = c;','let Claim { root, room, rule, tag } = c;').replace('rule: rule })','rule: rule, tag: v })')
def tg(name,ok,va,vb,use): o(name,ok,'let k = if (c) { '+SH(0)+'a } else { let q1 = shut(a); b }; let Claim { root: kr, room: ko, rule: kd, tag: kt } = k; let z = shut(Claim { root: kr, room: ko, rule: kd, tag: kt }); '+use,'',TG); L[-1]=(L[-1][0],ok,L[-1][2].replace('open(u8(2))',f'open(u8({va}))').replace('open(u8(3))',f'open(u8({vb}))').replace('fn relay','fn relay'))
tg('欄つき 範囲の中','良',2,3,idx('kt')); tg('欄つき 片方が範囲外','悪',2,200,idx('kt')); tg('欄つき もう片方が範囲外','悪',200,2,idx('kt')); tg('欄つき 確かめる','良',2,200,SAFE('kt')); tg('欄つき 条件で使う 逆','悪',2,200,'if (!c) { '+idx('kt')+' } else { u8(0) }')
# 5. 重ねた選択
def four(body): return 'match open(u8(1)) { Vacant => { let y1 = shut(a); shut(b) }, Sealed(x) => { match open(u8(0)) { Vacant => { let y1 = shut(a); let y2 = shut(b); shut(x) }, Sealed(y) => { '+body+' }, } }, }'
K12='let k1 = if (c) { let q2 = shut(b); a } else { let q1 = shut(a); b }; let k2 = if (d) { let q3 = shut(y); x } else { let q4 = shut(x); y }; let Claim { root: r1, room: o1, rule: d1 } = k1; let Claim { root: r2, room: o2, rule: d2 } = k2; '
C=lambda r,m,d: f'Claim {{ root: {r}, room: {m}, rule: {d} }}'
for n,ok,p,q in (('正しい組','良',C('r1','o1','d1'),C('r2','o2','d2')),('確保が逆','悪',C('r1','o2','d1'),C('r2','o1','d2')),('Domainが逆','悪',C('r1','o1','d2'),C('r2','o2','d1')),('根が逆','悪',C('r2','o1','d1'),C('r1','o2','d2')),('二重','悪',C('r1','o1','d1'),C('r1','o1','d1'))):
    o('二組 '+n,ok,four(K12+f'let z1 = shut({p}); let o = shut({q}); '+idx('o')))
SM=lambda pre,post='': 'let k1 = if (c) { let q2 = shut(b); a } else { let q1 = shut(a); b }; '+pre
o('二組 選んだ物どうしを選ぶ','良',four('let k1 = if (c) { let q2 = shut(b); a } else { let q1 = shut(a); b }; let k2 = if (d) { let q3 = shut(y); x } else { let q4 = shut(x); y }; let k = if (d) { let q5 = shut(k2); k1 } else { let q6 = shut(k1); k2 }; let o = shut(k); '+idx('o')))
o('重ね 腕の中で選んで範囲外に変える','悪','let k = if (c) { let i = if (d) { let q2 = shut(b); a } else { let q1 = shut(a); b }; '+CHG(200,'i')+' } else { let q5 = shut(a); b }; let o = shut(k); '+idx('o'))
o('重ね 腕の中で選ぶ','良','let k = if (c) { if (d) { let q2 = shut(b); a } else { let q1 = shut(a); b } } else { let q5 = shut(a); b }; let o = shut(k); '+idx('o'))
o('重ね 腕の中で選んで終え忘れ','悪','let k = if (c) { if (d) { a } else { let q1 = shut(a); b } } else { let q5 = shut(a); b }; let o = shut(k); '+idx('o'))
o('片方の腕が return','良','let k = if (c) { let q1 = shut(a); let q2 = shut(b); return u8(0); } else { let q5 = shut(a); b }; let o = shut(k); '+idx('o'))
o('片方の腕が return 終え忘れ','悪','let k = if (c) { let q1 = shut(a); return u8(0); } else { let q5 = shut(a); b }; let o = shut(k); '+idx('o'))
# 6. リンク：1人のまま戻す道で、中のリンクの先（別の生きた物 e）が腕の中で変わる
def ne(name,ok,arm,post,sel='aa',other='aa'):
    x='match try_allocate_one<Node>() { None => { let q = shutn(a); shutn(b) }, Some(eg) => { '+l.mkn('e',1).replace('let ed = lifetime_domain(); ','').replace('loan_read(ed)','loan_read(a3)').split('let e = Hold')[0]
    x=x.replace('let eo','let eo')
    L.append((name,ok,LN+'export(c) fn go(c: bool, d: bool) -> u8 { '+n2('let q0 = shutn(b); let Hold { root: a1, room: a2, rule: a3 } = a; match try_allocate_one<Node>() { None => { shutn('+HB('a')+') }, Some(eg) => { let OneBacking { allocation: eo, raw: ew } = eg; let ep = into_slot<Node>(ew); let er = loan_read(a3) { |s| initialize(ep, Node { seal: u8(1), next: Option<ptr<Node>>::None }, s) }; loan_read(a3) { |s| let w = ref_from_ptr(write, a1, s); let z = replace(w@next, Option<ptr<Node>>::Some(er)); unit }; let aa = '+HB('a')+'; let k = if (c) { '+arm+sel+' } else { '+other+' }; let Hold { root: kr, room: ko, rule: kd } = k; '+post+' }, }')+' }\nfn main() -> unit { unit }\n'))
RE='let o = loan_read(kd) { |s| let r = ref_from_ptr(read, kr, s); match read(r@next) { None => { u8(0) }, Some(p) => { let t8 = ref_from_ptr(read, p, s); read(t8@seal) }, } }; '
FE='let ee = loan_exclusive_read(kd) { |x| destroy(er, x) }; let we = erase_slot<Node>(ee); deallocate(eo, we); '
DN='let z5 = shutn(Hold { root: kr, room: ko, rule: kd }); '
IA='let Hold { root: i1, room: i2, rule: i3 } = aa; '
WE='loan_read(i3) { |s| let w = ref_from_ptr(write, er, s); store(w@seal, u8(200)) }; '
IB='Hold { root: i1, room: i2, rule: i3 }'
ne('外の物を指す 変えない','良','',RE+FE+DN+idx('o')); ne('外の物を指す 腕の中で先を範囲外に','悪',IA+WE,RE+FE+DN+idx('o'),IB); ne('外の物を指す 先を終えてからたどる','悪','',FE+RE+DN+idx('o')); ne('外の物を指す 先を終えずに終える','悪','',RE+DN+idx('o'))
if __name__=='__main__':
    for k in sys.argv[1:]:
        with ThreadPoolExecutor(4) as p: R=list(p.map(lambda g: run.run(k,g[2]),L))
        c=collections.Counter(); print('##',k)
        for (n,ok,t),(q,lb,g,r) in zip(L,R):
            c[ok+('受理' if q==0 else '断る')]+=1; f='  '
            if ok=='悪' and (q==0 or lb==0): f='!!! 誤受理'
            elif r and r!='動いた': f='!!! '+r
            elif (q==0)!=(lb==0): f='食い違い'
            print(f,ok,n,q,lb,g)
        print(dict(c))
