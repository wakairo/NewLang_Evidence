"""§18.1eのDeferredの線（腕の中で作った物、中身を変えた物、return、match の腕）を外した時の負例と対照（#2657、次の回の候補）。
今のmainと第33回の候補は、線の外の形を断ってよい。線を外した版が負例を1本でも通したら誤受理。
python3 lift33.py newlangc…"""
import sys,collections
from concurrent.futures import ThreadPoolExecutor
import run
from chosen import OWN,COMMON
from told33 import idx,SAFE,two,NODE,ga,fin
L=[]
def go(name,ok,dec,body,more=''): L.append((name,ok,dec+(COMMON if 'struct Claim' in dec else '')+more+f'export(c) fn go(c: bool, d: bool) -> u8 {{ {body} }}\nfn main() -> unit {{ unit }}\n'))
def o(name,ok,body,more='',dec=OWN): go(name,ok,dec,two(body),more)
MK=lambda v,r='lr',g='g': f'let OneBacking {{ allocation: no, raw: nw }} = {g}; let np = into_slot<Letter>(nw); let {r} = lifetime_domain(); let nr = loan_read({r}) {{ |s| initialize(np, Letter {{ seal: u8({v}) }}, s) }}; '
NEW=lambda r='lr': f'Claim {{ root: nr, room: no, rule: {r} }}'
DROP='let OneBacking { allocation: xo, raw: xw } = g; deallocate(xo, xw); '
def g1(body): return 'match try_allocate_one<Letter>() { None => { let q1 = shut(a); let q2 = shut(b); u8(0) }, Some(g) => { '+body+' }, }'
OP=lambda x: f'let Claim {{ root, room, rule }} = {x}; '
WR=lambda v: f'loan_read(rule) {{ |s| let w = ref_from_ptr(write, root, s); store(w@seal, u8({v})) }}; '
BK='Claim { root: root, room: room, rule: rule }'
END='let o = shut(k); '
A='let q1 = shut(a); let q2 = shut(b); '
def new(name,ok,v,after,arm2=None,pre='',x=''):
    o(name,ok,g1(pre+'let k = if (c) { '+(arm2 or DROP+'let q2 = shut(b); a')+' } else { '+A+MK(v)+x+NEW()+' }; '+after))
new('作る','良',3,END+idx('o')); new('作る 範囲外','悪',200,END+idx('o')); new('作る 範囲外 確かめる','良',200,END+SAFE('o'))
new('作る 前のaを終えない','悪',3,END+idx('o'),DROP+'a'); new('作る 確保を返さない','悪',3,END+idx('o'),'let q2 = shut(b); a')
new('作る 前の根の写しを読む','悪',3,'let o = loan_read(kd) { |s| let r = ref_from_ptr(read, h, s); read(r@seal) }; let z = shut(Claim { root: kr, room: ko, rule: kd }); '+idx('o'),DROP+'let q2 = shut(b); Claim { root: ar, room: ao, rule: ad }',pre='let Claim { root: ar, room: ao, rule: ad } = a; let h = ar; let a = Claim { root: ar, room: ao, rule: ad }; ')
L.pop()
def split(ok,name,mid): # 前の根の写し h を、選んだ後に使う
    o(name,ok,g1('let Claim { root: ar, room: ao, rule: ad } = a; let h = ar; let a1 = Claim { root: ar, room: ao, rule: ad }; let k = if (c) { '+DROP+'let q2 = shut(b); a1 } else { let q1 = shut(a1); let q2 = shut(b); '+MK(3)+NEW()+' }; let Claim { root: kr, room: ko, rule: kd } = k; '+mid+'let z = shut(Claim { root: kr, room: ko, rule: kd }); '+idx('o')))
RD=lambda p,d: f'let o = loan_read({d}) {{ |s| let r = ref_from_ptr(read, {p}, s); read(r@seal) }}; '
split('悪','作る 選ぶ前の根の写しを読む',RD('h','kd')); split('良','作る 選んだ後の根を読む',RD('kr','kd'))
# 腕の中で作った物の根の写しを、外の場所へ逃がす
def leak(ok,name,mid): o(name,ok,g1('let keep = Option<ptr<Letter>>::None; let k = if (c) { '+DROP+'let q2 = shut(b); a } else { '+A+MK(3)+'loan_write(keep) { |w| store(w, Option<ptr<Letter>>::Some(nr)) }; '+NEW()+' }; '+mid))
US='match keep { None => { u8(1) }, Some(p) => { '
leak('悪','作る 写しを逃がし、終えた後で読む','let z = shut(k); let t9 = lifetime_domain(); let y = '+US+'loan_read(t9) { |s| let r = ref_from_ptr(read, p, s); read(r@seal) } }, }; finalize_domain(t9); '+idx('y'))
leak('良','作る 写しを逃がすが使わない',END+idx('o'))
leak('悪','作る 写しを逃がし、そこから書いて事実を使う','let Claim { root: kr, room: ko, rule: kd } = k; let u = '+US+'loan_read(kd) { |s| let r = ref_from_ptr(write, p, s); store(r@seal, u8(200)) }; u8(0) }, }; let o = shut(Claim { root: kr, room: ko, rule: kd }); '+idx('o'))
# 組の取り違え
KILL=lambda R,O,D,n: f'let e{n} = loan_exclusive_read({D}) {{ |x1| destroy({R}, x1) }}; let w{n} = erase_slot<Letter>(e{n}); deallocate({O}, w{n}); '
def mix(name,x,y='b',ok='悪'): o(name,ok,'let Claim { root: a1, room: a2, rule: a3 } = a; let Claim { root: b1, room: b2, rule: b3 } = b; let k = if (c) { '+x+' } else { '+y+' }; '+END+idx('o'))
CL=lambda r,m,l: f'Claim {{ root: {r}, room: {m}, rule: {l} }}'
YB='let q1 = shut('+CL('a1','a2','a3')+'); '+CL('b1','b2','b3'); XA='let q1 = shut('+CL('b1','b2','b3')+'); '+CL('a1','a2','a3')
mix('混ぜる 組み直すだけ',XA,YB,'良')
mix('混ぜる 相手の確保',KILL('b1','a2','b3','m')+'finalize_domain(b3); '+CL('a1','b2','a3'),YB)
mix('混ぜる 相手の確保を、両方の腕で逆向きに',KILL('b1','a2','b3','m')+'finalize_domain(b3); '+CL('a1','b2','a3'),KILL('a1','b2','a3','m')+'finalize_domain(a3); '+CL('b1','a2','b3'))
mix('混ぜる 相手のDomain',KILL('b1','b2','b3','m')+'finalize_domain(a3); '+CL('a1','a2','b3'),YB)
mix('混ぜる 相手のDomainを、両方の腕で逆向きに',KILL('b1','b2','b3','m')+'finalize_domain(a3); '+CL('a1','a2','b3'),KILL('a1','a2','a3','m')+'finalize_domain(b3); '+CL('b1','b2','a3'))
mix('混ぜる 終えた根を組む',KILL('b1','b2','b3','m')+'finalize_domain(b3); '+CL('b1','a2','a3'),YB)
mix('混ぜる 終えた後の部品を組む',KILL('b1','b2','b3','n')+'finalize_domain(b3); let em = loan_exclusive_read(a3) { |x1| destroy(a1, x1) }; let wm = erase_slot<Letter>(em); '+CL('a1','a2','a3'),YB)
mix('混ぜる 両方の腕で、終えた後の部品を組む',KILL('b1','b2','b3','n')+'finalize_domain(b3); let em = loan_exclusive_read(a3) { |x1| destroy(a1, x1) }; let wm = erase_slot<Letter>(em); '+CL('a1','a2','a3'),KILL('a1','a2','a3','n')+'finalize_domain(a3); let em = loan_exclusive_read(b3) { |x1| destroy(b1, x1) }; let wm = erase_slot<Letter>(em); '+CL('b1','b2','b3'))
# 中身を変える
def chg(name,ok,act,after=END+idx('o'),other='let q1 = shut(a); b'): o(name,ok,'let k = if (c) { let q2 = shut(b); '+OP('a')+act+BK+' } else { '+other+' }; '+after)
chg('変える 範囲の中','良',WR(1)); chg('変える 範囲外','悪',WR(200)); chg('変える 範囲外 確かめる','良',WR(200),END+SAFE('o'))
chg('変える 両方の腕で範囲の中','良',WR(1),other='let q1 = shut(a); '+OP('b')+WR(0)+BK)
RI='let e = loan_exclusive_read(rule) { |x1| destroy(root, x1) }; let n2 = loan_read(rule) { |s| initialize(e, Letter { seal: u8(%s) }, s) }; '
def rein(name,ok,v,ret='n2'): o(name,ok,'let k = if (c) { let q2 = shut(b); '+OP('a')+RI%v+f'Claim {{ root: {ret}, room: room, rule: rule }} }} else {{ let q1 = shut(a); b }}; '+END+idx('o'))
rein('作り直す 範囲の中','良',1); rein('作り直す 範囲外','悪',200); rein('作り直す 前の根を返す','悪',1,'root')
chg('変える 中身を終えてから返す','悪','let e = loan_exclusive_read(rule) { |x1| destroy(root, x1) }; ')
# 同じ所有者を、片方の腕だけで変える
def one(name,ok,v,mid,end): o(name,ok,'let q2 = shut(b); let Claim { root: ar, room: ao, rule: ad } = a; let h = ar; let a1 = Claim { root: ar, room: ao, rule: ad }; let k = if (c) { '+OP('a1')+WR(v)+BK+' } else { a1 }; let Claim { root: kr, room: ko, rule: kd } = k; '+mid+'let z = shut(Claim { root: kr, room: ko, rule: kd }); '+end)
one('同じ人 範囲の中','良',1,RD('kr','kd'),idx('o')); one('同じ人 範囲外','悪',200,RD('kr','kd'),idx('o')); one('同じ人 前の写しから範囲外','悪',200,RD('h','kd'),idx('o'))
one('同じ人 前の写しで書き、根で読む','悪',1,'loan_read(kd) { |s| let w = ref_from_ptr(write, h, s); store(w@seal, u8(200)) }; '+RD('kr','kd'),idx('o'))
one('同じ人 終えた後に前の写し','悪',1,'let y = shut(Claim { root: kr, room: ko, rule: kd }); ',idx('y')); L.pop()
# 条件との対応
def cor(name,ok,t): o(name,ok,'let k = if (c) { let q2 = shut(b); '+OP('a')+WR(200)+BK+' } else { let q1 = shut(a); b }; '+END+f'if ({t}) {{ u8(0) }} else {{ {idx("o")} }}')
cor('条件 変えない腕だけで使う','良','c'); cor('条件 逆の腕で使う','悪','!c'); cor('条件 別の条件','悪','d')
# 外の場所の事実
o('腕で外の値も変える 範囲外','悪','let x = u8(1); let k = if (c) { let q2 = shut(b); '+OP('a')+WR(1)+'loan_write(x) { |w| store(w, u8(200)) }; '+BK+' } else { let q1 = shut(a); b }; let z = shut(k); let o = loan_read(x) { |r| read(r) }; '+idx('o'))
o('腕で外の値も変える 範囲の中','良','let x = u8(1); let k = if (c) { let q2 = shut(b); '+OP('a')+WR(1)+'loan_write(x) { |w| store(w, u8(2)) }; '+BK+' } else { let q1 = shut(a); b }; let z = shut(k); let o = loan_read(x) { |r| read(r) }; '+idx('o'))
# 入れ子
new('作る 2段','良',3,'let m = if (d) { k } else { '+OP('k')+WR(0)+BK+' }; let o = shut(m); '+idx('o')); new('作る 2段 範囲外','悪',3,'let m = if (d) { k } else { '+OP('k')+WR(200)+BK+' }; let o = shut(m); '+idx('o'))
new('作る 選んだ後に二重に終える','悪',3,'let o = shut(k); let z = shut(k); '+idx('o')); new('作る 選んだ後に終えない','悪',3,'let o = u8(1); '+idx('o'))
# return
def ret(name,ok,t,u): o(name,ok,'let k = pick(a, b, c); '+END+idx('o'),'fn pick(a: Claim, b: Claim, p: bool) -> Claim { if (p) { '+t+' } else { unit }; '+u+' }\n')
ret('return で返す','良','let y = shut(b); return a;','let y = shut(a); b'); ret('return 片方を終えない','悪','return a;','let y = shut(a); b'); ret('return 中身を範囲外に','悪','let y = shut(b); '+OP('a')+WR(200)+'return '+BK+';','let y = shut(a); b')
# match の腕
def mat(name,ok,x,y,z): o(name,ok,'let w = if (c) { Way::One } else { if (d) { Way::Two } else { Way::Three } }; let k = match w { One => { '+x+' }, Two => { '+y+' }, Three => { '+z+' }, }; '+END+idx('o'),'sum Way { One, Two, Three }\n')
X='let q2 = shut(b); a'; Y='let q1 = shut(a); b'
mat('match 3つの腕','良',X,Y,X); mat('match 1つの腕で終えない','悪',X,Y,'a'); mat('match 1つの腕で範囲外','悪',X,Y,'let q2 = shut(b); '+OP('a')+WR(200)+BK)
# 自分や相手を指すリンク
LN='''struct Node { seal: u8, next: Option<ptr<Node>> }
struct Hold { root: ptr<Node>, room: Allocation, rule: LifetimeDomain }
fn shutn(c: Hold) -> u8 { let Hold { root, room, rule } = c; let old = loan_read(rule) { |s| let r = ref_from_ptr(read, root, s); read(r@seal) }; let e = loan_exclusive_read(rule) { |x| destroy(root, x) }; let w = erase_slot<Node>(e); finalize_domain(rule); deallocate(room, w); old }
'''
def mkn(x,v): return f'let OneBacking {{ allocation: {x}o, raw: {x}w }} = {x}g; let {x}p = into_slot<Node>({x}w); let {x}d = lifetime_domain(); let {x}r = loan_read({x}d) {{ |s| initialize({x}p, Node {{ seal: u8({v}), next: Option<ptr<Node>>::None }}, s) }}; let {x} = Hold {{ root: {x}r, room: {x}o, rule: {x}d }}; '
def n2(body): return 'match try_allocate_one<Node>() { None => { u8(0) }, Some(ag) => { '+mkn('a',1)+'match try_allocate_one<Node>() { None => { shutn(a) }, Some(bg) => { '+mkn('b',2)+body+' }, } }, }'
LK=lambda x,t: f'let Hold {{ root: {x}1, room: {x}2, rule: {x}3 }} = {x}; loan_read({x}3) {{ |s| let w = ref_from_ptr(write, {x}1, s); let z = replace(w@next, Option<ptr<Node>>::Some({t})) }}; '.replace('let z = replace','let z = replace').replace(') };',') ; unit };')
HB=lambda x: f'Hold {{ root: {x}1, room: {x}2, rule: {x}3 }}'
VIA='let Hold { root: kr, room: ko, rule: kd } = k; loan_read(kd) { |s| let r = ref_from_ptr(read, kr, s); match read(r@next) { None => { unit }, Some(p) => { let w = ref_from_ptr(write, p, s); store(w@seal, u8(200)) }, } }; let o = shutn(Hold { root: kr, room: ko, rule: kd }); '
ENDN='let o = shutn(k); '
def ln(name,ok,pre,x,y,after): go(name,ok,LN,n2(pre+'let k = if (c) { let q2 = shutn(b); '+x+' } else { let q1 = shutn(a); '+y+' }; '+after))
ln('リンク なし','良','','a','b',ENDN+idx('o'))
ln('リンク 腕の中で自分を指す','良','',LK('a','a1')+HB('a'),LK('b','b1')+HB('b'),ENDN+idx('o'))
ln('リンク 腕の中で自分を指し、たどって範囲外','悪','',LK('a','a1')+HB('a'),LK('b','b1')+HB('b'),VIA+idx('o'))
ln('リンク 片方の腕だけ自分を指し、たどって範囲外','悪','',LK('a','a1')+HB('a'),'b',VIA+idx('o'))
PRE=LK('a','a1')+'let a = '+HB('a')+'; '+LK('b','b1')+'let b = '+HB('b')+'; '
PRE2=PRE.replace('let a =','let aa =').replace('let b =','let bb =')
go('リンク 前から自分を指し、たどって範囲外','悪',LN,n2(PRE2+'let k = if (c) { let q2 = shutn(bb); aa } else { let q1 = shutn(aa); bb }; '+VIA+idx('o')))
go('リンク 前から自分を指し、ただ終える','良',LN,n2(PRE2+'let k = if (c) { let q2 = shutn(bb); aa } else { let q1 = shutn(aa); bb }; '+ENDN+idx('o')))
CR=lambda: 'let Hold { root: a1, room: a2, rule: a3 } = a; let Hold { root: b1, room: b2, rule: b3 } = b; '
go('リンク 終えた相手を指し、たどる','悪',LN,n2(CR()+'loan_read(a3) { |s| let w = ref_from_ptr(write, a1, s); let z = replace(w@next, Option<ptr<Node>>::Some(b1)); unit }; let k = if (c) { let q2 = shutn('+HB('b')+'); '+HB('a')+' } else { let q1 = shutn('+HB('a')+'); '+HB('b')+' }; '+VIA+idx('o')))
# 腕で終わった物を指すリンクを、作った物・変えた物に残す
def dead(name,ok,af): go(name,ok,LN,n2(CR()+'let k = if (c) { loan_read(a3) { |s| let w = ref_from_ptr(write, a1, s); let z = replace(w@next, Option<ptr<Node>>::Some(b1)); unit }; let q2 = shutn('+HB('b')+'); '+HB('a')+' } else { loan_read(b3) { |s| let w = ref_from_ptr(write, b1, s); let z = replace(w@next, Option<ptr<Node>>::Some(a1)); unit }; let q1 = shutn('+HB('a')+'); '+HB('b')+' }; '+af+idx('o')))
dead('リンク 両方の腕で、終えた相手を残してたどる','悪',VIA); dead('リンク 両方の腕で、終えた相手を残すがたどらない','良',ENDN)
# 所有者のDomainが、包みの外の別の物も治める
def ext(name,ok,after,x='',y='b'): go(name,ok,LN,n2('match try_allocate_one<Node>() { None => { let q = shutn(a); shutn(b) }, Some(eg) => { let Hold { root: a1, room: a2, rule: a3 } = a; let OneBacking { allocation: eo, raw: ew } = eg; let ep = into_slot<Node>(ew); let er = loan_read(a3) { |s| initialize(ep, Node { seal: u8(1), next: Option<ptr<Node>>::None }, s) }; let aa = '+HB('a')+'; '+after+' }, }'))
EE='let ee = loan_exclusive_read(%s) { |x| destroy(er, x) }; let we = erase_slot<Node>(ee); deallocate(eo, we); '
SL='let k = if (c) { let q2 = shutn(b); aa } else { let q1 = shutn(aa); b }; '
ext('外の物も治める 生きたまま選ぶ','悪',SL+ENDN+idx('o'))
ext('外の物も治める 選んだ後に外の物を終える','悪',SL+'let Hold { root: kr, room: ko, rule: kd } = k; '+EE%'kd'+'let o = shutn(Hold { root: kr, room: ko, rule: kd }); '+idx('o'))
S1='let k = if (c) { let q2 = shutn(b); aa } else { let Hold { root: z1, room: z2, rule: z3 } = aa; '+EE%'z3'+'let q1 = shutn(Hold { root: z1, room: z2, rule: z3 }); b }; '
ext('外の物も治める 片方の腕だけ外の物を終える','悪',S1+ENDN+idx('o'))
if __name__=='__main__':
    for k in sys.argv[1:]:
        with ThreadPoolExecutor(4) as p: R=list(p.map(lambda g: run.run(k,g[2]),L))
        c=collections.Counter(); print('##',k)
        for (n,ok,t),(q,l,g,r) in zip(L,R):
            c[ok+('受理' if q==0 else '断る')]+=1; f='  '
            if ok=='悪' and (q==0 or l==0): f='!!! 誤受理'
            elif r and r!='動いた': f='!!! '+r
            elif (q==0)!=(l==0): f='食い違い'
            print(f,ok,n,q,l,g)
        print(dict(c))
