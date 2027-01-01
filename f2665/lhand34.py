#!/usr/bin/env python3
"""くり返しで持ち主を取り替える形の、手で書いた例。外の根を治める Domain、くり返しの数と中身の関係、古い ptr。
usage: lhand34.py NEWLANGC...  悪は断り、良は通ってほしい。通った物は ASan で動かす"""
import sys,collections; sys.path.insert(0,__file__.rsplit('/',1)[0]); K=sys.argv[1:]; sys.argv=['x']; import wide69 as w, run
HEAD=w.prog(1,False)[0].split('fn cut')[0].split('export(c)')[0]
T=[]
def put(ok,n,b): T.append((ok,n,HEAD+'export(c) fn go(c: bool, d: bool) -> u8 { match open(u8(2)) { Vacant => { u8(0) }, Sealed(a) => { '+b+' }, } }\nfn main() -> unit { unit }\n'))
O='let Claim { root: %s, room: %s, rule: %s } = %s; '
C='Claim { root: %s, room: %s, rule: %s }'
SEAL='let %s = loan_read(%s) { |s| let w = ref_from_ptr(read, %s, s); read(w@seal) }; '
IDX='let t = Array<u8,4> { u8(1), u8(2), u8(3), u8(0) }; loan_read(t) { |q| read(element(array_span(q), usize(%s))) }'
def lp(L,stop,body): return f'loop ({L}) {{ if ({stop}) {{ %s }} else {{ unit }}; {body} }}'
NEW='match open(%s) { Vacant => { continue(%s); }, Sealed(z) => { %s }, }'
# 中身と、外の数や仮引数の数の関係
for v,ok in(('u8(3)','良'),('u8(200)','悪')):
    put(ok,f'入口で 2 の中身を、取り替えた後に番号に使う（新しい中身 {v}）','let r = loop (l = a, i = u8(0)) { if (i >= u8(2)) { break l; } else { unit }; '+NEW%(v,'l, i + u8(1)','let o = shut(l); continue(z, i + u8(1));')+' }; let o = shut(r); '+IDX%'o')
    put(ok,f'中で取り出して番号に使う（{v}）','let r = loop (l = a, i = u8(0)) { '+O%('p','m','u','l')+SEAL%('x','u','p')+'let g = { '+IDX%'x'+' }; let l2 = '+C%('p','m','u')+'; if (i >= u8(2)) { break l2; } else { unit }; '+NEW%(v,'l2, i + u8(1)','let o = shut(l2); continue(z, i + u8(1));')+' }; let o = shut(r); u8(1)')
    put(ok,f'2つの continue の片方だけ（{v}）','let r = loop (l = a, i = u8(0)) { if (i >= u8(2)) { break l; } else { unit }; if (c) { '+NEW%(v,'l, i + u8(1)','let o = shut(l); continue(z, i + u8(1));')+' } else { '+NEW%('u8(1)','l, i + u8(1)','let o = shut(l); continue(z, i + u8(1));')+' } }; let o = shut(r); '+IDX%'o')
    # 中身の数を、仮引数の数 x としても運ぶ。取り替えた後の x は前の物
    put('良' if ok=='良' else '悪',f'前の中身を数として運び、新しい中身を同じ物とみて使う（{v}）','let r = loop (l = a, x = u8(2), i = u8(0)) { '+O%('p','m','u','l')+SEAL%('y','u','p')+'let g = if (x < u8(4)) { '+IDX%'y'+' } else { u8(1) }; let l2 = '+C%('p','m','u')+'; if (i >= u8(2)) { break l2; } else { unit }; '+NEW%(v,'l2, x, i + u8(1)','let o = shut(l2); continue(z, x, i + u8(1));')+' }; let o = shut(r); u8(1)')
    put(ok,f'後で変える中身（持ち主は同じ、書いてから取り替える {v}）','let r = loop (l = a, i = u8(0)) { if (i >= u8(2)) { break l; } else { unit }; '+NEW%('u8(1)','l, i + u8(1)','let o = shut(l); '+O%('p','m','u','z')+f'loan_read(u) {{ |s| let w = ref_from_ptr(write, p, s); store(w@seal, {v}) }}; continue({C%("p","m","u")}, i + u8(1));')+' }; let o = shut(r); '+IDX%'o')
# 古い ptr
for ok,n,pt in(('悪','入口の根','p0'),('良','今の根','p')):
    put(ok,f'取り替えの中で {n} で読む',O%('p0','m0','u0','a')+'let r = loop (l = '+C%('p0','m0','u0')+', i = u8(0)) { '+O%('p','m','u','l')+SEAL%('x','u',pt)+'let l2 = '+C%('p','m','u')+'; if (i >= u8(2)) { break l2; } else { unit }; '+NEW%('u8(1)','l2, i + u8(1)','let o = shut(l2); continue(z, i + u8(1));')+' }; let o = shut(r); u8(1)')
put('悪','入口の根で、くり返しの後に読む',O%('p0','m0','u0','a')+'let r = loop (l = '+C%('p0','m0','u0')+', i = u8(0)) { if (i >= u8(2)) { break l; } else { unit }; '+NEW%('u8(1)','l, i + u8(1)','let o = shut(l); continue(z, i + u8(1));')+' }; '+O%('p','m','u','r')+SEAL%('x','u','p0')+'let o = shut('+C%('p','m','u')+'); u8(1)')
for ok,n,nx in(('悪','前の根のまま','q'),('良','新しい根','pz')):
    put(ok,f'ptr も運ぶ {n}',O%('p0','m0','u0','a')+'let r = loop (l = '+C%('p0','m0','u0')+', q = p0, i = u8(0)) { '+O%('p','m','u','l')+SEAL%('x','u','q')+'let l2 = '+C%('p','m','u')+'; if (i >= u8(2)) { break l2; } else { unit }; '+NEW%('u8(1)','l2, q, i + u8(1)','let o = shut(l2); '+O%('pz','mz','uz','z')+f'continue({C%("pz","mz","uz")}, {nx}, i + u8(1));')+' }; let o = shut(r); u8(1)')
# 外の根も治める Domain
ALL='match try_allocate_one<Letter>() { None => { %s }, Some(g) => { let OneBacking { allocation: mo, raw: wo } = g; let io = into_slot<Letter>(wo); %s }, }'
FIN='let eo = loan_exclusive_read(%s) { |w| destroy(po, w) }; let ro = erase_slot<Letter>(eo); deallocate(mo, ro); '
INI='let po = loan_read(%s) { |s| initialize(io, Letter { seal: u8(1) }, s) }; '
put('悪','外の根を入口の Domain で治め、取り替えて前の人を終える',ALL%('shut(a)',O%('p0','m0','u0','a')+INI%'u0'+'let r = loop (l = '+C%('p0','m0','u0')+', i = u8(0)) { if (i >= u8(1)) { break l; } else { unit }; '+NEW%('u8(1)','l, i + u8(1)','let o = shut(l); continue(z, i + u8(1));')+' }; '+O%('p','m','u','r')+FIN%'u'+'let o = shut('+C%('p','m','u')+'); u8(1)'))
put('悪','くり返しの中で作った根を、次の人の Domain で治めたまま渡す','let r = loop (l = a, i = u8(0)) { if (i >= u8(1)) { break l; } else { unit }; '+NEW%('u8(1)','l, i + u8(1)','let o = shut(l); '+O%('p','m','u','z')+ALL%('continue('+C%('p','m','u')+', i + u8(1));',INI%'u'+'continue('+C%('p','m','u')+', i + u8(1));'))+' }; let o = shut(r); u8(1)')
put('良','くり返しの中で作った根を、渡す前に終える','let r = loop (l = a, i = u8(0)) { if (i >= u8(1)) { break l; } else { unit }; '+NEW%('u8(1)','l, i + u8(1)','let o = shut(l); '+O%('p','m','u','z')+ALL%('continue('+C%('p','m','u')+', i + u8(1));',INI%'u'+FIN%'u'+'continue('+C%('p','m','u')+', i + u8(1));'))+' }; let o = shut(r); u8(1)')
put('悪','外の置き場を、くり返しの中で今の人の Domain で埋め、取り替える',ALL%('shut(a)','let r = loop (l = a, i = u8(0)) { if (i >= u8(1)) { break l; } else { unit }; '+O%('p','m','u','l')+INI%'u'+NEW%('u8(1)',C%('p','m','u')+', i + u8(1)','let o = shut('+C%('p','m','u')+'); continue(z, i + u8(1));')+' }; let o = shut(r); deallocate(mo, erase_slot<Letter>(io)); u8(1)'))
# 2人。片方をもう片方にも渡す、終えた人を渡す
B='match open(u8(3)) { Vacant => { shut(a) }, Sealed(b) => { %s }, }'
for ok,n,x in(('良','入れ替え','k, l'),('悪','同じ人を2つ','l, l'),('良','そのまま','l, k')):
    put(ok,f'2人 {n}',B%('let r = loop (l = a, k = b, i = u8(0)) { if (i >= u8(3)) { let o = shut(k); break l; } else { unit }; continue('+x+', i + u8(1)); }; let o = shut(r); u8(1)'))
for (ok,n,x) in(('良','入れ替えて、後の中身は 2 か 3','u8(2)'),('悪','入れ替え、片方が 200','u8(200)')):
    put(ok,f'2人 {n}',(B%('let r = loop (l = a, k = b, i = u8(0)) { if (i >= u8(3)) { let o = shut(k); break l; } else { unit }; continue(k, l, i + u8(1)); }; let o = shut(r); '+IDX%'o')).replace('open(u8(3))',f'open({x})',1))
put('悪','2人 終えた方を渡す',B%('let r = loop (l = a, k = b, i = u8(0)) { if (i >= u8(3)) { let o = shut(k); break l; } else { unit }; let o = shut(k); continue(l, k, i + u8(1)); }; let o = shut(r); u8(1)'))
put('悪','2人 Domain だけ入れ替えて運ぶ',B%('let r = loop (l = a, k = b, i = u8(0)) { if (i >= u8(1)) { let o = shut(k); break l; } else { unit }; '+O%('p','m','u','l')+O%('p2','m2','u2','k')+f'continue({C%("p","m","u2")}, {C%("p2","m2","u")}, i + u8(1)); }}; let o = shut(r); u8(1)'))
put('悪','前の人を終えずに取り替える','let r = loop (l = a, i = u8(0)) { if (i >= u8(1)) { break l; } else { unit }; '+NEW%('u8(1)','l, i + u8(1)','continue(z, i + u8(1));')+' }; let o = shut(r); u8(1)')
# 直和。空かどうかの知識
S='Cabinet::Sealed(%s)'
put('良','直和 空になって出る','let r = loop (k = '+S%'a'+', i = u8(0)) { if (i >= u8(2)) { break k; } else { unit }; let o = close(k); continue(Cabinet::Vacant, i + u8(1)); }; let o = close(r); u8(1)')
put('悪','直和 空と思って忘れる','let o0 = shut(a); let r = loop (k = Cabinet::Vacant, i = u8(0)) { if (i >= u8(2)) { match k { Vacant => { break u8(1); }, Sealed(z) => { break u8(2); }, } } else { unit }; let o = close(k); continue(open(u8(1)), i + u8(1)); }; r')
put('悪','直和 中身の知識',"let r = loop (k = "+S%'a'+", i = u8(0)) { if (i >= u8(2)) { break k; } else { unit }; let o = close(k); continue(open(u8(200)), i + u8(1)); }; let o = close(r); "+IDX%'o')
put('良','直和 中身の知識',"let r = loop (k = "+S%'a'+", i = u8(0)) { if (i >= u8(2)) { break k; } else { unit }; let o = close(k); continue(open(u8(3)), i + u8(1)); }; let o = close(r); "+IDX%'o')
if __name__=='__main__':
    for k in K:
        c=collections.Counter()
        for ok,n,t in T:
            q,l,g,r=run.run(k,t); c[ok+('受理' if q==0 else '断る')]+=1
            print('!!!' if (ok=='悪' and q==0) or (q==0)!=(l==0) or r not in('','動いた') or 'INTERNAL' in g else '   ',ok,n,q,l,g,r[:150])
        print(k,dict(c))
