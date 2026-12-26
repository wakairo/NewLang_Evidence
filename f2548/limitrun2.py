# mainが断り never が受理する、くり返しと呼出しの手書きの例。動かして危険なら bad。
#   python3 limitrun2.py newlangc…
import sys
from limitsrc import run
P='fn f(s: span<read,u8>, n: usize) -> unit { %s }\nfn main() -> unit { unit }\n'
S={ # 最初の周の値（0）と矛盾する腕が、後の周で通る
'loop/arm':P%'let k = loop (i = usize(0)) { if (i < n) { if (usize(3) < i) { let e = read(element(s, i)); unit } else { unit }; continue(i + usize(1)); } else { break i; } }; unit',
'loop/arm2':P%'let k = loop (i = usize(0), a = usize(1)) { if (i < n) { if (a < i) { let e = read(element(s, i)); unit } else { unit }; continue(i + usize(1), a); } else { break i; } }; unit',
'loop/after':P%'let k = loop (i = usize(0)) { if (i < n) { continue(i + usize(1)); } else { break i; } }; if (usize(3) < k) { let e = read(element(s, k)); unit } else { unit }',
'loop/eq':P%'let k = loop (i = usize(0)) { if (i < n) { if (i == usize(7)) { let e = read(element(s, i)); unit } else { unit }; continue(i + usize(1)); } else { break i; } }; unit'}
# 値を替えた後の比べ。替える前の事実と矛盾する
R='struct R { a: usize }\n'
S.update({'field/after':R+P%'let o = R { a: n }; if (o@a < usize(3)) { loan_write(o) { |w| let old = replace(w@a, usize(9)); unit }; if (usize(5) < o@a) { let e = read(element(s, o@a)); unit } else { unit } } else { unit }',
'field/loan':R+P%'let o = R { a: n }; if (o@a < usize(3)) { loan_write(o) { |w| store(w@a, usize(9)) }; if (usize(5) < o@a) { let e = read(element(s, o@a)); unit } else { unit } } else { unit }',
'field/loop':R+P%'let o = R { a: usize(0) }; let k = loop (i = usize(0)) { if (i < n) { if (usize(5) < o@a) { let e = read(element(s, o@a)); unit } else { unit }; loan_write(o) { |w| store(w@a, i) }; continue(i + usize(1)); } else { break i; } }; unit'})
# 1つの呼出しの値と矛盾する腕が、別の呼出しで通る
for w,c in {'one':'g(s, usize(0));','two':'g(s, usize(0)); g(s, usize(9));'}.items():
    S['call/'+w]='fn g(s: span<read,u8>, i: usize) -> unit { if (usize(5) < i) { let e = read(element(s, i)); unit } else { unit } }\n'+P%(c+' unit')
# 範囲の読取りのほか、最初の値・前の値なら成り立つ引き算でも試す
import re
for n,t in list(S.items()): S[n+'/sub']=re.sub(r'read\(element\(s, ([^()]+)\)\)',r'usize(5) - \1',t)
if __name__=='__main__':
    for n,t in S.items(): print(n,[run(k,t) for k in sys.argv[1:]])
