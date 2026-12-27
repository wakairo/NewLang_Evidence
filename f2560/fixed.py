# 手で書いた例（#2560）。python3 fixed.py newlangc
# 左の形の正しい答えは ok、no（どの理由で断ってもよい）、または、右に書いた今の形と同じ合否・同じ符号。右の形は今の main で確かめてある（python3 fixed.py --old newlangc）
import sys
from ops import ck
U='a: usize, b: usize, c: usize, p: bool, q: bool'; E='\nfn main() -> unit { unit }\n'
def f(r,e,ps=U,pre=''): return pre+f'fn f({ps}) -> {r} {{ {e} }}'+E
W='struct W { done: bool, n: usize }\nfn odd(x: usize) -> bool { { x % usize(2) } == usize(1) }\n'; Wp='w: ref<read,W>, p: bool, q: bool, a: usize, b: usize'
S='s: span<read,u8>, i: usize, j: usize, p: bool'; X='x: i8, y: i8, z: i8'; Mm='x: m8, y: m8, z: m8'; B='x: u8, y: u8, z: u8, k: usize'
T=[ # 名前, 並べた形, 正しい答え, 今の形
('守りの後の割り算',f('bool','b != usize(0) && a / b > c || p'),'ok',f('bool','{ { b != usize(0) } && { { a / b } > c } } || p')),
('守りの無い割り算',f('bool','p || a / b > c && q'),'no',f('bool','p || { { { a / b } > c } && q }')),
('守りが || の向こう',f('bool','b != usize(0) || a / b > c && q'),'no',f('bool','{ b != usize(0) } || { { { a / b } > c } && q }')),
('守りが後ろ',f('bool','a / b > c && b != usize(0)'),'no',f('bool','{ { a / b } > c } && { b != usize(0) }')),
('守りが || の片方だけ',f('bool','b != usize(0) && p || a / b > c'),'no',f('bool','{ { b != usize(0) } && p } || { { a / b } > c }')),
('守りの否定',f('bool','b == usize(0) || a / b > c && q'),'ok',f('bool','{ b == usize(0) } || { { { a / b } > c } && q }')),
('否定した守り',f('bool','!{ b == usize(0) } && a / b > c'),'ok',f('bool','{ if (b == usize(0)) { false } else { true } } && { { a / b } > c }')),
('! が && の全体に付くと誤る',f('bool','!p && q || a / b > c'),'no',f('bool','{ { if (p) { false } else { true } } && q } || { { a / b } > c }')),
('途中の足し算の範囲',f('usize','a + b - c'),'no',f('usize','{ a + b } - c')),
('途中の足し算の範囲、答えは必ず収まる',f('usize','a + b - b'),'no',f('usize','{ a + b } - b')),
('途中の引き算の範囲、答えは必ず収まる',f('usize','a - b + b'),'no',f('usize','{ a - b } + b')),
('途中の掛け算の範囲、答えは必ず収まる',f('u8','x * y / y',B),'no',f('u8','{ x * y } / y',B)),
('左から引く',f('usize','if (b <= a) { a - b - c } else { c }'),'no',f('usize','if (b <= a) { { a - b } - c } else { c }')),
('左から引く、守りあり',f('usize','if (b <= a && c <= a - b) { a - b - c } else { c }'),'ok',f('usize','if ({ b <= a } && { c <= { a - b } }) { { a - b } - c } else { c }')),
('割ってから掛ける',f('u8','x / u8(16) * u8(16)',B),'ok',f('u8','{ x / u8(16) } * u8(16)',B)),
('掛けてから割る',f('u8','x * u8(16) / u8(16)',B),'no',f('u8','{ x * u8(16) } / u8(16)',B)),
('余りと足し算',f('usize','a % usize(8) + b % usize(8)'),'ok',f('usize','{ a % usize(8) } + { b % usize(8) }')),
('符号付きの途中の値',f('i8','x + y - y',X),'no',f('i8','{ x + y } - y',X)),
('符号付きの割り算の端',f('bool','y != i8(0) && x / y > z',X),'no',f('bool','{ y != i8(0) } && { { x / y } > z }',X)),
('mN は回り込む',f('m8','x + y * z - x',Mm),'ok',f('m8','{ x + { y * z } } - x',Mm)),
('mN の単項の - と掛け算',f('m8','-x * y + z',Mm),'ok',f('m8','{ { -x } * y } + z',Mm)),
('mN の - の後の -',f('m8','x - -y',Mm),'ok',f('m8','x - { -y }',Mm)),
('範囲の守り',f('bool','i < len(s) && read(element(s, i)) == u8(0) || p',S),'ok',f('bool','{ { i < len(s) } && { read(element(s, i)) == u8(0) } } || p',S)),
('範囲の守りが無い項',f('bool','p || i < len(s) && read(element(s, j)) == u8(0)',S),'no',f('bool','p || { { i < len(s) } && { read(element(s, j)) == u8(0) } }',S)),
('範囲の守り、添字の計算',f('bool','i < len(s) && len(s) - i > usize(1) && read(element(s, i + usize(1))) == u8(0)',S),'ok',f('bool','{ i < len(s) } && { { { len(s) - i } > usize(1) } && { read(element(s, { i + usize(1) })) == u8(0) } }',S)),
('if の条件の後で使う',f('usize','if (b != usize(0) && a >= c || p && b > usize(3)) { a / b } else { c }'),'ok',f('usize','if ({ { b != usize(0) } && { a >= c } } || { p && { b > usize(3) } }) { a / b } else { c }')),
('if の条件の後で使う、片方だけ',f('usize','if (b != usize(0) && a >= c || p) { a / b } else { c }'),'no',f('usize','if ({ { b != usize(0) } && { a >= c } } || p) { a / b } else { c }')),
('else の側で使う',f('usize','if (b == usize(0) || p && q) { c } else { a / b }'),'ok',f('usize','if ({ b == usize(0) } || { p && q }) { c } else { a / b }')),
('shift と比較',f('bool','x << usize(1) > y && p',B+', p: bool'),'ok',f('bool','{ { x << usize(1) } > y } && p',B+', p: bool')),
('shift の数の守り',f('bool','k < usize(8) && x >> k == y || x == z',B),'ok',f('bool','{ { k < usize(8) } && { { x >> k } == y } } || { x == z }',B)),
('shift の数の守りが無い',f('bool','x == z || x >> k == y',B),'no',f('bool','{ x == z } || { { x >> k } == y }',B)),
('来ない項の0割り（§7.4：届く道が無いので、前提は要らない）',f('bool','false && u8(1) / u8(0) == x',B),'ok',f('bool','false && { { u8(1) / u8(0) } == x }',B)),
('否定：呼出し',f('bool','!odd(a) && p',Wp,W),'ok',f('bool','{ if (odd(a)) { false } else { true } } && p',Wp,W)),
('let で受ける',f('usize','let r = a % usize(8) * usize(2) + usize(1); r'),'ok',f('usize','let r = { { a % usize(8) } * usize(2) } + usize(1); r')),
('return で返す',f('usize','return a % usize(8) * usize(2) + usize(1);'),'ok',f('usize','return { { a % usize(8) } * usize(2) } + usize(1);')),
('引数に置く',f('bool','odd(a % usize(8) * usize(2) + usize(1))',Wp,W),'ok',f('bool','odd({ { a % usize(8) } * usize(2) } + usize(1))',Wp,W)),
('欄に置く',f('W','W { done: p && q || p, n: a % usize(8) + usize(1) }',Wp,W),'ok',f('W','W { done: { p && q } || p, n: { a % usize(8) } + usize(1) }',Wp,W)),
('文の先頭の { }',f('usize','{ a % usize(8) + usize(1) } * usize(2)'),'ok',f('usize','{ { a % usize(8) } + usize(1) } * usize(2)')),
# 読み方の規則。今の形は無い
('否定：欄',f('bool','!read(w@done) && p',Wp,W),'ok',None),
('否定：2つの束縛',f('bool','!p && !q || p && q'),'ok',None),
('比較の連鎖',f('bool','a < b < c'),'no',None),('等号の連鎖',f('bool','a == b == c'),'no',None),('比較と等号',f('bool','a < b == p'),'no',None),
('間に計算のある連鎖',f('bool','a < b + c < b'),'no',None),
('丸かっこ',f('usize','(a % usize(8) + usize(1)) * usize(2)'),'no',None),('丸かっこだけ',f('bool','(p && q) || p'),'no',None),
('shift と足し算',f('u8','x << usize(1) + usize(1)',B),'no',None),('足し算と shift',f('u8','x % u8(3) + y % u8(3) << usize(1)',B),'no',None),
('shift を2つ',f('u8','x >> usize(1) >> usize(1)',B),'no',None),('掛け算と shift',f('u8','x % u8(3) * u8(2) >> usize(1)',B),'no',None),
('否定：数',f('bool','!a && p'),'no',None),('否定：比較の左だけ',f('bool','!a == b'),'no',None),('否定：bool の比較',f('bool','!p == q'),'no',None),
('bool に足す',f('bool','p + q && p'),'no',None),('比較と論理の型',f('bool','a && b < c'),'no',None),
('違う型の計算が並ぶ',f('usize','a % usize(8) + x % u8(3)','a: usize, x: u8'),'no',None),
('uN の単項の -',f('u8','-x + y',B),'no',None),
]
if __name__=='__main__':
    k=sys.argv[-1]; bad=0
    for n,new,want,old in T:
        o=ck(k,old) if old else None
        if old and (o=='OK')!=(want=='ok'): print('!!! 今の形',n,o); bad+=1
        if '--old' in sys.argv: continue
        g=ck(k,new); say=[]
        if (g=='OK')!=(want=='ok'): say.append('誤受理' if want=='no' else '断った')
        if old and g!=o: say.append(f'今の形は {o}')
        if g.startswith('?'): say.append('符号の無い終わり方')
        if say: print('!!!',n,g,say); bad+=1
    print(len(T),'本、食い違い',bad)
