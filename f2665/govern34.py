"""持ち主のDomainが、包みの外の別の根も治める時の負例（第34回）。合流、関数、くり返しの仮引数。python3 govern34.py newlangc…"""
import sys,run
from lift33 import *
L=[]
NEWH='fn openn(v: u8, old: Hold) -> Hold { match try_allocate_one<Node>() { None => { old }, Some(g) => { let q = shutn(old); '+mkn('n','V').replace('ng;','g;').replace('u8(V)','v')+'n }, } }\n'
# 確保しないで作り直す（Domainも新しくする）
RENEW='fn renew(c: Hold) -> Hold { let Hold { root, room, rule } = c; let e = loan_exclusive_read(rule) { |x| destroy(root, x) }; let w = erase_slot<Node>(e); finalize_domain(rule); let f = lifetime_domain(); let i = into_slot<Node>(w); let n = loan_read(f) { |s| initialize(i, Node { seal: u8(1), next: Option<ptr<Node>>::None }, s) }; Hold { root: n, room: room, rule: f } }\n'
def t(n,ok,after): L.append((n,ok,LN+RENEW+'export(c) fn go(c: bool, d: bool) -> u8 { '+n2('match try_allocate_one<Node>() { None => { let q = shutn(a); shutn(b) }, Some(eg) => { let Hold { root: a1, room: a2, rule: a3 } = a; let OneBacking { allocation: eo, raw: ew } = eg; let ep = into_slot<Node>(ew); let er = loan_read(a3) { |s| initialize(ep, Node { seal: u8(1), next: Option<ptr<Node>>::None }, s) }; let aa = '+HB('a')+'; '+after+' }, }')+' }\nfn main() -> unit { unit }\n'))
Q='let q2 = shutn(b); '; D1='let Hold { root: kr, room: ko, rule: kd } = k; '+EE%'kd'+'let o = shutn(Hold { root: kr, room: ko, rule: kd }); '
LP=lambda b:'let k = loop (x = aa, i = u8(0)) { if (i < u8(2)) { '+b+' } else { break x; } }; '
t('直 先に外の根を終える','良',Q+'let k = aa; '+D1+idx('o')); t('直 外の根を残す','悪',Q+'let o = shutn(aa); '+idx('o')); t('関数 作り直す','悪',Q+'let k = renew(aa); let o = shutn(k); '+idx('o'))
t('くり返し そのまま運び、先に外の根を終える','良',Q+LP('continue(x, i + u8(1));')+D1+idx('o'))
t('くり返し そのまま運び、外の根を残す','悪',Q+LP('continue(x, i + u8(1));')+'let o = shutn(k); '+idx('o'))
t('くり返し 周ごとに作り直す','悪',Q+LP('continue(renew(x), i + u8(1));')+'let o = shutn(k); '+idx('o'))
t('くり返し 条件で作り直す','悪',Q+LP('let n = if (d) { renew(x) } else { x }; continue(n, i + u8(1));')+'let o = shutn(k); '+idx('o'))
t('くり返し 別の人に替え、外の根を残す','悪','let k = loop (x = aa, y = b, i = u8(0)) { if (i < u8(2)) { continue(y, x, i + u8(1)); } else { let q = shutn(y); break x; } }; let o = shutn(k); '+idx('o'))
t('if 外の根も治める人と選び、残す','悪','let k = if (c) { '+Q+'aa } else { let q1 = shutn(aa); b }; let o = shutn(k); '+idx('o'))
t('if 両腕で外の根を終えてから選ぶ','良','let k = if (c) { '+Q+'let Hold { root: z1, room: z2, rule: z3 } = aa; '+EE%'z3'+'Hold { root: z1, room: z2, rule: z3 } } else { let Hold { root: z1, room: z2, rule: z3 } = aa; '+EE%'z3'+'let q1 = shutn(Hold { root: z1, room: z2, rule: z3 }); b }; let o = shutn(k); '+idx('o'))
# 外の根のDomainが1人（作り直さない）なら、合流の後に終えてよい
t('if 1人のまま変えて、後で外の根を終える','良',Q+'let k = if (c) { let Hold { root: z1, room: z2, rule: z3 } = aa; loan_read(z3) { |s| let w = ref_from_ptr(write, z1, s); store(w@seal, u8(2)) }; Hold { root: z1, room: z2, rule: z3 } } else { aa }; '+D1+idx('o'))
t('if 片方の腕だけ作り直し、後で外の根を終える','悪',Q+'let k = if (c) { renew(aa) } else { aa }; '+D1+idx('o'))
if __name__=='__main__':
    for k in sys.argv[1:]:
        print('##',k)
        for n,ok,s in L: q,l,g,r=run.run(k,s); print('!!! 誤受理' if ok=='悪' and q==0 else '食い違い' if (q==0)!=(l==0) else '!!! '+r if r not in('','動いた') else '  ',ok,n,q,l,g)
