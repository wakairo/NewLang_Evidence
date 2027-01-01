"""根が外側のDomainに属する包み（§§18.1e、34.9）。使い方: ext.py NEWLANGC"""
import os,re
exec(open(os.path.dirname(os.path.abspath(__file__))+'/forms.py').read().split("bad=0\nfor t,S")[0])
A=EXT.index('  let k = if (p)'); Z=EXT.index('  let E { at, mem } = k;')
HEAD=EXT[:A]; TAIL='}, } }, } }\n'
FN='fn fe(d: LifetimeDomain, x: E) -> LifetimeDomain { let E { at, mem } = x; let e = loan_exclusive_read(d) { |z| destroy(at, z) }; deallocate(mem, erase_slot<Node>(e)); d }\n'
def fe(v,d='d1'): return '{ let E { at, mem } = '+v+'; let e = loan_exclusive_read('+d+') { |z| destroy(at, z) }; deallocate(mem, erase_slot<Node>(e)); u8(0) }'
def rd(v,d='d1'): return 'loan_read('+d+') { |s| let r = ref_from_ptr(read, '+v+', s); read(r@v) }'
FD='finalize_domain(d1); finalize_domain(d2); '
OUT='let E { at, mem } = k; let v = '+rd('at')+'; let e = loan_exclusive_read(d1) { |z| destroy(at, z) }; deallocate(mem, erase_slot<Node>(e)); '+FD+'v '
def t(k,n,body,d2='d1'):
    print('-',k,n,'：',' / '.join(map(str,ask(N,HEAD%d2+body+TAIL,True))))
def sel(j,A,B):
    if j=='match': return 'let t = if (p) { T::X } else { T::Y }; let k = '+join(j,A,B)+'; '
    return 'let k = '+join(j,A,B)+'; '
HEAD=HEAD.replace('struct E ','sum T { X, Y }\nstruct E ')
RE='let E { at: qa, mem: qm } = a; '
SETE=RE+'loan_read(d1) { |s| let w = ref_from_ptr(write, qa, s); store(w@v, u8(5)) }; E { at: qa, mem: qm }'
NEWE=RE+'let e0 = loan_exclusive_read(d1) { |z| destroy(qa, z) }; let n = loan_read(d1) { |s| initialize(e0, Node { next: Option<ptr<Node>>::None, v: u8(7) }, s) }; E { at: n, mem: qm }'
EL='let x = '+fe('a')+'; b'
for j in('if','match','break'):
    x='let x = '+fe('b')+'; '
    for n,A_ in(('そのまま','a'),('組み直す',RE+'E { at: qa, mem: qm }'),('変える',SETE),('作り直す',NEWE)): t('良',n+'/'+j,sel(j,x+A_,EL)+OUT)
    t('悪','Domainが腕で違う/'+j,sel(j,x.replace('(d1)','(d2)')+'a',EL)+OUT,'d2')
    t('悪','選ばない方を忘れる/'+j,sel(j,'a',EL)+OUT)
    t('悪','選ばない方の根だけ残す/'+j,sel(j,'let E { at: z1, mem: z2 } = b; '+'a',EL)+OUT)
    t('悪','部品を混ぜる/'+j,sel(j,'let E { at: pa, mem: ma } = a; let E { at: pb, mem: mb } = b; let x = '+fe('E { at: pa, mem: mb }')+'; E { at: pb, mem: ma }',EL)+OUT)
    t('悪','終えた根で組む/'+j,sel(j,x+NEWE.replace('at: n','at: qa'),EL)+OUT)
    t('悪','選ぶ前のptrで読む/'+j,sel(j,x+'a',EL)+'let v = '+rd('p2')+'; let x2 = '+fe('k')+'; '+FD+'v ')
    t('悪','根が残るDomainを先に終える/'+j,sel(j,x+'a',EL)+FD+'let x2 = '+fe('k')+'; u8(0) ')
    t('悪','選んだ後に元を終える/'+j,sel(j,x+'a',EL)+'let x2 = '+fe('k')+'; let x3 = '+fe('a')+'; '+FD+'u8(0) ')
    t('悪','選んだ人を忘れてDomainを終える/'+j,sel(j,x+'a',EL)+FD+'u8(0) ')
    t('悪','選んだ根を終えた後にptrで読む/'+j,sel(j,x+'a',EL)+'let E { at, mem } = k; let e = loan_exclusive_read(d1) { |z| destroy(at, z) }; let v = '+rd('at')+'; deallocate(mem, erase_slot<Node>(e)); '+FD+'v ')
    t('悪','片方だけの範囲/'+j,sel(j,x+SETE.replace('u8(5)','u8(200)'),EL)+OUT.replace('let v = '+rd('at'),'let v0 = '+rd('at')+'; let v = v0 + u8(100)'))
    t('良','全部の範囲/'+j,sel(j,x+SETE,EL)+OUT.replace('let v = '+rd('at'),'let v0 = '+rd('at')+'; let v = v0 + u8(250)'))
# 選ばない方を残す。どちらも外に残る形は持ち主の数が合わない
LP=lambda b,out='let q = '+fe('y')+'; break x;',par='x = a, y = b':'let k = loop ('+par+', i = u8(0)) { if (i < u8(3)) { '+b+' } else { '+out+' } }; '
C='continue(y, x, i + u8(1));'
t('良','くり返し 入れ替える',LP(C)+OUT)
t('良','くり返し 時々入れ替える',LP('if (p) { '+C+' } else { continue(x, y, i + u8(1)); }')+OUT)
t('良','くり返し 変えて渡す',LP(SETE.replace('= a;','= x;').replace('E { at: qa, mem: qm }','let n = E { at: qa, mem: qm }; continue(y, n, i + u8(1));') if 0 else 'let E { at: qa, mem: qm } = x; loan_read(d1) { |s| let w = ref_from_ptr(write, qa, s); store(w@v, u8(5)) }; continue(y, E { at: qa, mem: qm }, i + u8(1));')+OUT)
REN='let E { at: qa, mem: qm } = x; let e0 = loan_exclusive_read(d1) { |z| destroy(qa, z) }; let n = loan_read(d1) { |s| initialize(e0, Node { next: Option<ptr<Node>>::None, v: u8(7) }, s) }; '
t('良','くり返し 作り直して渡す',LP(REN+'continue(y, E { at: n, mem: qm }, i + u8(1));')+OUT)
t('悪','くり返し 終えた根で渡す',LP(REN+'continue(y, E { at: qa, mem: qm }, i + u8(1));')+OUT)
t('悪','くり返し 混ぜて渡す',LP('let E { at: pa, mem: ma } = x; let E { at: pb, mem: mb } = y; continue(E { at: pa, mem: mb }, E { at: pb, mem: ma }, i + u8(1));')+OUT)
t('悪','くり返し Domainが違う',LP(C)+OUT,'d2')
t('悪','くり返し Domainが違う、両方のDomainで終える',LP(C,'let q = '+fe('y','d2')+'; break x;')+OUT,'d2')
t('悪','くり返し 忘れる',LP(C,'break x;')+OUT)
t('悪','くり返し 前のptrで読む',LP(C)+'let v = '+rd('p1')+'; let x2 = '+fe('k')+'; '+FD+'v ')
t('悪','くり返し 周の中で外のDomainを終える',LP('finalize_domain(d1); '+C)+OUT)
t('悪','くり返し 根が残るDomainを先に終える',LP(C)+FD+'let x2 = '+fe('k')+'; u8(0) ')
t('悪','くり返し 前の周のptrを運ぶ',LP('let v = '+rd('q')+'; let E { at: qa, mem: qm } = x; let h = qa; let e0 = loan_exclusive_read(d1) { |z| destroy(qa, z) }; let n = loan_read(d1) { |s| initialize(e0, Node { next: Option<ptr<Node>>::None, v: u8(7) }, s) }; continue(y, E { at: n, mem: qm }, h, i + u8(1));',par='x = a, y = b, q = p1')+OUT)
t('悪','くり返し xを2度渡す',LP('continue(x, x, i + u8(1));')+OUT)
t('悪','くり返し 2つの根が同じと見て、片方のptrで他方を読む',LP('let E { at: qa, mem: qm } = y; let e0 = loan_exclusive_read(d1) { |z| destroy(qa, z) }; let h = qa; let n = loan_read(d1) { |s| initialize(e0, Node { next: Option<ptr<Node>>::None, v: u8(7) }, s) }; let v = '+rd('h')+'; continue(x, E { at: n, mem: qm }, i + u8(1));')+OUT)
