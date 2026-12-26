# 第13回の2本目（#2525）の a・c・d・e・f の形。道具と答えの決め方は ../f2516/loops.py と同じ（解釈器が全部の入力で決める）。
# python3 loops13.py [newlangc…]
import sys,os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../f2516'))
import loops
E=loops.E; ES=E%('s','k'); SUB='let q = subspan(s, usize(0), k);'
RD=lambda i:f'read(element(s, {i})) == u8(0)'
loops.C.clear(); loops.C.update({
# a: 0なら break、残りの道で引く
'zero':('loop (i = len(s)) { if (i == usize(0)) { break i; } else { }; let at = i - usize(1); '+E%('s','at')+' if (c) { continue(at); } else { break i; } }',SUB,
  [('i == usize(0)','i == usize(1)'),('{ break i; } else { };','{ if (c) { break i; } else { }; unit } else { };'),('else { break i; } }','else { break i + usize(1); } }'),('i = len(s)','i = len(t)'),('i = len(s)','i = n'),('i - usize(1)','i - usize(2)')]),
'zero-two':('loop (i = len(s), a = usize(0)) { if (i == usize(0)) { break a; } else { unit }; let at = i - usize(1); if (c) { if (at == usize(0)) { break i; } else { unit }; let b = at - usize(1); '+E%('s','b')+' continue(at, b); } else { continue(at, at); } }',SUB,
  [('at == usize(0)','i == usize(0)'),('{ break a; } else { unit }','{ unit } else { unit }'),('continue(at, b)','continue(at, i + usize(1))'),('at - usize(1)','at - usize(2)')]),
# c: 数えた個数を、終わった後に長さとして使う
'count':('loop (i = usize(0), k = usize(0)) { if (i < len(s)) { if ('+RD('i')+') { continue(i + usize(1), k); } else { continue(i + usize(1), k + usize(1)); } } else { break k; } }',SUB,
  [('k + usize(1))','k + usize(2))'),('k = usize(0)','k = usize(1)'),('i < len(s)','i < len(t)'),('continue(i + usize(1), k);','continue(i + usize(1), i + usize(2));'),('break k;','break k + usize(1);')]),
'count-room':('loop (i = usize(0), k = usize(0)) { if (i < len(s)) { if ('+RD('i')+') { continue(i + usize(1), k); } else { continue(i + usize(1), k + usize(1)); } } else { break k; } }','let g = len(s) - k;',
  [('k + usize(1))','k + usize(2))'),('i = usize(0)','i = usize(0), z = usize(0)')][:1]+[('len(s) - k','len(t) - k')]),
# d: 2つの状態が入れ替わる
'flip':('if (usize(1) < len(s)) { loop (i = usize(0), a = usize(0), b = usize(1)) { if (i < usize(3)) { '+E%('s','a')+' let g = read(element(s, b)); continue(i + usize(1), b, a); } else { break a; } } } else { return usize(0); }',ES,
  [('b = usize(1)','b = usize(2)'),('usize(1) < len(s)','usize(0) < len(s)'),('b, a)','b + usize(1), a)'),('break a;','break i;'),('usize(1) < len(s)','usize(1) < len(t)')]),
'flip-best':('if (usize(0) < len(s)) { loop (i = usize(0), a = usize(0), b = usize(0)) { if (i < len(s)) { if (read(element(s, a)) < read(element(s, i))) { continue(i + usize(1), i, a); } else { continue(i + usize(1), b, a); } } else { break b; } } } else { return usize(0); }',ES,
  [('usize(0) < len(s)','usize(0) <= len(s)'),('i, a)','i + usize(1), a)'),('b = usize(0)','b = n'),('break b;','break i;'),('b, a)','b, i + usize(1))')]),
# e: loopの結果を次のloopや外側のloopで使う
'chain':('let m = loop (i = usize(0)) { if (i < len(s)) { if ('+RD('i')+') { break i; } else { continue(i + usize(1)); } } else { break i; } }; loop (j = m) { if (usize(0) < j) { let d = j - usize(1); '+E%('s','d')+' continue(d); } else { break m; } }',SUB,
  [('else { break i; } };','else { break i + usize(1); } };'),('j = m','j = m + usize(1)'),('i < len(s)','i < len(t)'),('{ break i; } else { continue','{ break i + usize(2); } else { continue'),('break m;','break m + usize(1);')]),
'nest':('loop (i = usize(0)) { if (i < len(s)) { let e = loop (j = i) { if (j < len(s)) { if ('+RD('j')+') { break j; } else { continue(j + usize(1)); } } else { break j; } }; let w = subspan(s, i, e - i); if (e < len(s)) { continue(e + usize(1)); } else { break e; } } else { break i; } }',SUB,
  [('j = i)','j = usize(0))'),('e < len(s)','e <= len(s)'),('break e;','break e + usize(1);'),('e - i','e'),('{ break j; } else { continue','{ break usize(0); } else { continue')]),
# b の範囲版: 輪の位置を剰余で戻す
'ring':('if (usize(0) < len(s)) { let p0 = n % len(s); loop (i = usize(0), p = p0) { if (i < usize(3)) { '+E%('s','p')+' let y = p + usize(1); let z = y % len(s); continue(i + usize(1), z); } else { break p; } } } else { return usize(0); }',ES,
  [('usize(0) < len(s)','usize(0) < len(t)'),('p = p0','p = n'),('y % len(s)','y % usize(4)'),('usize(1), z)','usize(1), y)'),('break p;','break i;')]),
# d の3つ組: 1つの関係が落ちると、それに頼った残りも落ちる（回を重ねて初めて外れる）
'flip3':('if (usize(1) < len(s)) { loop (i = usize(0), a = usize(0), b = usize(1), d = usize(1)) { if (i < usize(5)) { '+E%('s','a')+' continue(i + usize(1), b, d, d); } else { break a; } } } else { return usize(0); }',ES,
  [('b, d, d)','b, d, d + usize(1))'),('b, d, d)','b, d, i)'),('d = usize(1)','d = usize(2)'),('usize(1) < len(s)','usize(0) < len(s)'),('d = usize(1)','d = n')]),
# g: 両方の腕で成り立つ関係だけが合流の後に残る
'arm-step':('if (n <= len(s)) { unit } else { return usize(0); }; if (n < len(s)) { n + usize(1) } else { n }',SUB,
  [('if (n < len(s))','if (c)'),('if (n < len(s))','if (n < len(t))'),('else { n }','else { n + usize(1) }'),('n + usize(1) }','n + usize(2) }'),('if (n <= len(s))','if (n <= len(t))')]),
'arm-min':('if (n < len(s)) { n } else { len(s) }',SUB,
  [('else { len(s) }','else { len(t) }'),('if (n < len(s))','if (n < len(t))'),('if (n < len(s))','if (len(s) < n)'),('{ n }','{ len(t) }')]),
'arm-both':('if (c) { if (n <= len(s)) { unit } else { return usize(0); }; unit } else { if (n < len(s)) { unit } else { return usize(0); }; unit }; n',SUB,
  [('n < len(s)','n < len(t)'),('n <= len(s)','n <= len(t)'),('n < len(s)) { unit } else { return usize(0); }','n < len(s)) { unit } else { unit }'),('n <= len(s)) { unit } else { return usize(0); }','n <= len(s)) { unit } else { unit }')]),
'arm-reason':('let a = len(t); if (a <= len(s)) { if (n <= a) { unit } else { return usize(0); }; unit } else { if (n <= len(s)) { unit } else { return usize(0); }; unit }; n',SUB,
  [('a <= len(s)','len(s) <= a'),('n <= a','a <= n'),('n <= len(s)','n <= a')]),
'arm-loop':('if (n <= len(s)) { unit } else { return usize(0); }; loop (i = usize(0), j = n) { if (i < usize(4)) { let y = if (j < len(s)) { j + usize(1) } else { j }; continue(i + usize(1), y); } else { break j; } }',SUB,
  [('j < len(s)','c'),('j < len(s)','j <= len(s)'),('else { j };','else { j + usize(1) };'),('n <= len(s)','n <= len(t)'),('j < len(s)','j < len(t)'),('else { j };','else { i };')]),
# h: 2つの位置を持ち回る
'two-pos':('loop (k = usize(0), j = usize(0)) { if (j < len(s)) { '+E%('s','k')+' let g = read(element(s, j)); let y = k + usize(1); continue(y, y * usize(2)); } else { break k; } }',SUB,
  [('continue(y, y * usize(2))','continue(y * usize(2), y)'),('k = usize(0)','k = n'),('break k;','break j;'),('j < len(s)','j < len(t)'),('continue(y, y * usize(2))','continue(y + usize(2), y)')]),
'heap-down':('if (n < len(s)) { unit } else { return usize(0); }; loop (k = n) { '+E%('s','k')+' let j = k * usize(2); if (j < len(s)) { if (j == usize(0)) { break k; } else { unit }; continue(j); } else { break k; } }',ES,
  [('n < len(s)','n <= len(s)'),('j < len(s)','j <= len(s)'),('break k; } }','break j; } }'),('continue(j)','continue(j + usize(1))')]),
# a: break と continue で抜けた腕の後の条件。条件つきの抜けは何も言わない
'skip':('loop (i = usize(0), a = usize(0)) { if (len(s) <= i) { break a; } else { unit }; if (i == usize(1)) { continue(i + usize(1), a); } else { unit }; '+E%('s','i')+' if (i < usize(3)) { continue(i + usize(1), i); } else { break i; } }',SUB,
  [('{ break a; } else { unit }','{ if (c) { break a; } else { unit }; unit } else { unit }'),('len(s) <= i','len(s) < i'),('{ break a; } else { unit }','{ unit } else { break a; }'),('len(s) <= i','len(t) <= i'),('break i;','break i + usize(2);')]),
})
# f: 関係の数の上限に当てる（無関係な関係12個の後）
loops.PLACE['crowd']=lambda L,U:' '.join(f'let z{i} = n % usize({i+2}); if (z{i} <= len(t)) {{ unit }} else {{ return usize(0); }};' for i in range(12))+' '+loops.use(L,U)
if __name__=='__main__': exec(compile(open(loops.__file__).read().split("if __name__=='__main__':")[1].replace('\n    ','\n').strip(),'main','exec'),vars(loops)|{'sys':sys})
