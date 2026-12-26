from shapes3 import *
print('=====')
un=lambda b:s.S+F+'fn go() -> unit {\n'+b+'unit }\nfn main() -> unit { go() }\n'
w=lambda v,x='o@b',c='':'let v = %s; let old = loan_write(%s) { |w| %sreplace(w, v) };'%(v,x,c)
I='if (p < usize(2)) { u8(6) } else { u8(9) }'
u=lambda b:b.replace('let old = ','')
T={'own, bound, call if':W+s.L(w('f(p)')),'own, UNbound, call if':W+s.L(u(w('f(p)'))),
'own, bound, inline if':W+s.L(w(I)),'own, UNbound, inline if':W+s.L(u(w(I))),
'own, bound, scalar local':'let o = u8(1);\n'+s.L(w('f(p)','o')),
'own, UNbound, scalar local':'let o = u8(1);\n'+s.L(u(w('f(p)','o'))),
'own, bound, const':W+s.L(w('u8(6)')),'own, UNbound, const':W+s.L(u(w('u8(6)'))),
'own, bound, value from field':W+s.L(w('o@a')),
'own, bound, no loop':W+'let p = usize(1);'+w('f(p)'),
'own, bound, let read = o@b instead':W+s.L('let v = f(p); let old = o@b; '+u(w('f(p)')).replace('let v = f(p);','')),
}
for k,v in T.items():s.run(un(v),k)
for k,v in T.items():s.run(s.S+F+'fn main() -> unit {\n'+v+al('')+'unit }\n',k.replace('own','main+alloc'))
