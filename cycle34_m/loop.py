"""くり返しの仮引数で持ち主を取り替えて運ぶ形（§18.1e、#2657）。使い方: loop.py NEWLANGC"""
import os,re
exec(open(os.path.dirname(os.path.abspath(__file__))+'/forms.py').read().split("bad=0\nfor t,S")[0])
HP='struct O { h: HeapArray<u8>, v: u8 }\nfn mk(x: HeapArray<u8>, v: u8) -> O { O { h: x, v: v } }\nfn fin(o: O) -> u8 { let O { h, v } = o; release_heap(h); v }\n'
W='export(c) fn go(p: bool) -> u8 {{ match {al} {{ None => {{ u8(0) }}, Some(g1) => {{ let a = mk(g1, u8(1)); match {al} {{ None => {{ fin(a) }}, Some(g2) => {{ let b = mk(g2, u8(2)); {b} }}, }} }}, }} }}\n'
def both(n,b,ptr=True,heap=True):
    r=[]
    if ptr: r.append('ptr '+'/'.join(ask(n,PRE+W.format(al='try_allocate_one<Node>()',b=b),True)))
    if heap: r.append('HeapArray '+'/'.join(ask(n,HP+W.format(al='try_heap_array<u8>(usize(4))',b=b),True)))
    print('-',n,'：',' ; '.join(r))
L='loop (x = a, y = b, i = u8(0)) { if (i < u8(%s)) { %s } else { let e = fin(%s); break x; } }'
both('一つを運ぶだけ','let z = fin(b); let k = loop (x = a, i = u8(0)) { if (i < u8(3)) { continue(x, i + u8(1)); } else { break x; } }; fin(k)')
both('入れ替える','let k = '+L%('3','continue(y, x, i + u8(1));','y')+'; fin(k)')
both('時々入れ替える','let k = '+L%('3','if (p) { continue(y, x, i + u8(1)); } else { continue(x, y, i + u8(1)); }','y')+'; fin(k)')
both('運ぶ物を条件で選ぶ','let k = loop (x = a, r = Option<O>::Some(b), i = u8(0)) { if (i < u8(3)) { match r { None => { continue(x, Option<O>::None, i + u8(1)); }, Some(o) => { let e = fin(x); continue(o, Option<O>::None, i + u8(1)); }, } } else { let e = match r { None => { u8(0) }, Some(o) => { fin(o) }, }; break x; } }; fin(k)')
both('周ごとに作り直す','let z = fin(b); let k = loop (x = a, i = u8(0)) { if (i < u8(3)) { continue({ '+AGAIN.replace('= a;','= x;')+'O { at: n, mem: mem, life: life } }, i + u8(1)); } else { break x; } }; fin(k)',heap=False)
both('誤り 2度渡す','let k = '+L%('3','continue(y, y, i + u8(1));','y')+'; fin(k)')
both('誤り 元を終える','let k = '+L%('3','continue(y, x, i + u8(1));','y')+'; fin(a)')
both('誤り 入れ替えた後の前の ptr','let O { at, mem, life } = a; let old = at; let a = O { at: at, mem: mem, life: life }; let k = '.replace('= a;','= a;')+L%('3','continue(y, x, i + u8(1));','y')+'; '+CO+'let v = loan_read(life) { |s| let r = ref_from_ptr(read, old, s); read(r@v) }; '+END+'v',heap=False)
both('誤り 1周だけの中身','let k = loop (x = a, y = b, i = u8(0)) { if (i < u8(2)) { continue(y, x, i + u8(1)); } else { let e = fin(y); break x; } }; '+CO+f'let v = {RD}; let u = v + u8(254); '+END+'u',heap=False)
