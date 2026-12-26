import shapes as s
W=s.W;F='fn f(p: usize) -> u8 { if (p < usize(2)) { u8(6) } else { u8(9) } }\nfn g(p: usize) -> u8 { u8(6) }\n'
w=lambda v,x='o@b':'let v = %s; loan_write(%s) { |w| replace(w, v) };'%(v,x)
V={'call with if, field':W+s.L(w('f(p)')),
'call plain, field':W+s.L(w('g(p)')),
'inline if, field':W+s.L(w('if (p < usize(2)) { u8(6) } else { u8(9) }')),
'call with if, fixed arg':W+s.L(w('f(usize(1))')),
'call with if, scalar local':'let o = u8(1);\n'+s.L(w('f(p)','o')),
'call with if, no write':W+s.L('let v = f(p);'),
'call outside loop, field':W+'let v = f(usize(1));\n'+s.L('loan_write(o@b) { |w| replace(w, v) };'),
'write after loop':W+s.L('let v = f(p);')+w('f(usize(3))'),
'write const + unused call':W+s.L('let v = f(p); loan_write(o@b) { |w| replace(w, u8(3)) };'),
'call with if, no loop':W+'let p = usize(1);'+w('f(p)'),
'call with if, field, 1 turn only read':W+s.L('let z = o@b; let v = f(p);'),
}
import os
for k,v in V.items():s.run(s.S+F+'fn main() -> unit {\n'+v+'unit\n}\n',k)
s.run(s.S+F+'fn go(q: usize) -> unit {\n'+W+s.L(w('f(p)'))+'unit }\nfn main() -> unit { go(usize(1)) }\n','in own function')
