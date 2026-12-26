from shapes2 import *
import sys
print('-----')
w=lambda v,x='o@b':'let v = %s; let old = loan_write(%s) { |w| replace(w, v) };'%(v,x)
al=s.al
V={'bound old, call if':W+s.L(w('f(p)')),'bound old, plain call':W+s.L(w('g(p)')),'bound old, inline if':W+s.L(w('if (p < usize(2)) { u8(6) } else { u8(9) }')),
'bound old, const':W+s.L(w('u8(6)')),'bound old, scalar local, call if':'let o = u8(1);\n'+s.L(w('f(p)','o')),
'bound old, no loop, call if':W+'let p = usize(1);'+w('f(p)'),'bound old, no loop, const':W+w('u8(6)'),
'bound old, field of same type first':W+s.L(w('f(p)','o@a')),
'bound old, last statement unit, call if':W+s.L(w('f(p)')+' old;'),
}
F2=F.replace('u8(6)','u8(103)').replace('u8(9)','u8(167)')
for k,v in V.items():s.run(s.S+F+'fn main() -> unit {\n'+v+'unit\n}\n',k)
s.run(s.S+F2+'fn main() -> unit {\n'+V['bound old, call if']+'unit\n}\n','other constants')
s.run(s.S+F2+'fn main() -> unit {\n'+V['bound old, call if']+'}\n','no unit tail')
s.run(s.S+F+'fn go() -> unit {\n'+V['bound old, call if']+'unit }\nfn main() -> unit { go() }\n','in own function')
s.run(s.S+F+'fn main() -> unit {\n'+V['bound old, call if'].replace('< usize(4)','< usize(1)')+'unit\n}\n','one turn')
