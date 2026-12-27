"""貸した中で選ぶ形の追加。python3 loan.py newlangc。選ばない形も断るかを並べて見る。"""
import sys
from pick import *
exe=sys.argv[1]
m1,_=make(1,1); m2,_=make(2,200)
def o(i): return f'let {"_xy"[i]} = Own {{ p: p{i}, a: a{i}, d: d{i} }}; '
Z='let Own { p: p5, a: a5, d: d5 } = o; '+rd('p5','d5')+fin(5)+'n'
inl='if (c) { '+end('y',3)+'x } else { '+end('x',4)+'y }'
E2='fn end(o: Own) -> unit { '+end('o',5)+'unit }\n'
R={
'x@d を貸した中で、その場で選んで終える':f'let k = loan_read(x@d) {{ |s| let o = {inl}; end(o); u8(1) }}; n',
'x@d を貸した中で、xを終えるだけ':'let k = loan_read(x@d) { |s| end(x); u8(1) }; end(y); n',
'x@d を貸した中で、yだけ終える(良い)':'let k = loan_read(x@d) { |s| end(y); u8(1) }; end(x); n',
'x@d を貸した中でrefを持ち、yを終えて読む(良い)':'let q = read(x@p); let k = loan_read(x@d) { |s| let r = ref_from_ptr(read, q, s); end(y); read(r@v) }; end(x); n',
'x@d を貸した中でrefを持ち、選んで読む':f'let q = read(x@p); let k = loan_read(x@d) {{ |s| let r = ref_from_ptr(read, q, s); let o = {inl}; let k = read(r@v); end(o); k }}; n',
'x@d を貸した中でrefを持ち、pickして読む':'let q = read(x@p); let k = loan_read(x@d) { |s| let r = ref_from_ptr(read, q, s); let o = pick(x, y, c); let k = read(r@v); end(o); k }; n',
'x@d のrefを読んだ後、外で選ぶ(良い)':'let q = read(x@p); let k = loan_read(x@d) { |s| let r = ref_from_ptr(read, q, s); read(r@v) }; let o = pick(x, y, c); end(o); n',
'選んだoの印を貸して読む(良い)':'let o = pick(x, y, c); let Own { p: p5, a: a5, d: d5 } = o; let k = loan_read(d5) { |s| let r = ref_from_ptr(read, p5, s); read(r@v) }; end(Own { p: p5, a: a5, d: d5 }); n',
'選んだoの印を貸した中でoを終える':'let o = pick(x, y, c); let Own { p: p5, a: a5, d: d5 } = o; let k = loan_read(d5) { |s| let r = ref_from_ptr(read, p5, s); end(Own { p: p5, a: a5, d: d5 }); read(r@v) }; n',
'関数へrefを渡し、その関数がpick':'let k = loan_read(d1) { |s| let r = ref_from_ptr(read, p1, s); bad(r, x, y, c) }; n',
}
HD=PICK+E2+'fn bad(r: ref<read, Node>, x: Own, y: Own, c: bool) -> u8 { let o = pick(x, y, c); let k = read(r@v); end(o); k }\n'
for k,b in R.items(): print(k,'|',run(exe,(k,'',prog(2,m1+m2+o(1)+o(2)+b,HD)))[2])
# bad の定義だけ（mainから呼ばない）
print('定義だけ', run(exe,('','',H+HD+'fn main() -> unit { unit }\n'))[2])
