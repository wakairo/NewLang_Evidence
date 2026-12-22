S="sum Sig { Idle, Val(u8), Big(u8) }\n"
A=lambda n,s:"match try_allocate_one<u8>() { None => { %s }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); %s }, }"%(n,s)
def w(n,t): open('/tmp/w/k/'+n+'.nl','w').write(t)
bodies={ # Val body using v; other arms
 'one':(A('u8(9)','v'),'{ u8(0) }','{ u8(3) }'),
 'one-sole':(A('u8(9)','v'),'{ return u8(0); }','{ return u8(3); }'),
 'one-bind-sole':("let y = "+A('u8(9)','v')+"; y",'{ return u8(0); }','{ return u8(3); }'),
 'nest':(A('u8(9)',"let z = "+A('u8(8)','v')+"; z"),'{ u8(0) }','{ u8(3) }'),
 'nest-sole':(A('u8(9)',"let z = "+A('u8(8)','v')+"; z"),'{ return u8(0); }','{ return u8(3); }'),
 'two':("let y = "+A('u8(9)','v')+"; "+A('u8(9)','v'),'{ u8(0) }','{ u8(3) }'),
 'two-sole':("let y = "+A('u8(9)','v')+"; "+A('u8(9)','v'),'{ return u8(0); }','{ return u8(3); }'),
 'each':(A('u8(9)','v'),'{ '+A('u8(1)','u8(0)')+' }','{ u8(3) }'),
 'three-nest':(A('u8(9)',"let z = "+A('u8(8)',"let q = "+A('u8(7)','v')+"; q")+"; z"),'{ u8(0) }','{ u8(3) }'),
 'after':("v",'{ u8(0) }','{ u8(3) }'),
 'in-if':("if (v == u8(4)) { "+A('u8(9)','v')+" } else { v }",'{ u8(0) }','{ u8(3) }'),
 'in-if-sole':("if (v == u8(4)) { "+A('u8(9)','v')+" } else { return v; }",'{ u8(0) }','{ u8(3) }'),
}
for n,(b,i,g) in bodies.items():
  for tag,arg,want in(('',"Sig::Val(u8(4))",4),):
    post = ("let o = %s; o"%A('u8(9)','u8(4)')) if n=='after' else None
    def fn(sig,m,pre): 
        mm="match %s { Idle => %s, Val(p) => { let v = %s; %s }, Big(%s) => %s, }"%(m,i,pre,b,'_',g)
        return "fn f(%s) -> u8 { %s }\n"%(sig, mm if not post else "let e = %s; %s"%(mm,post))
    main="fn main() -> unit { let a = Sig::Val(u8(4)); let x = %s; assert(x == u8(4)); let b = Sig::Idle; let y = %s; unit }\n"
    w(n+'-val',S+fn('s: Sig','s','p')+main%('f(a)','f(b)'))
    w(n+'-ref',S+fn('r: ref<read,Sig>','r','read(p)')+main%('loan_read(a) { |r| f(r) }','loan_read(b) { |r| f(r) }'))
    w(n+'-wref',S+fn('r: ref<write,Sig>','r','read(p)')+main%('loan_write(a) { |r| f(r) }','loan_write(b) { |r| f(r) }'))
    # IF twin: two arms only
    if n!='after':
        w(n+'-if',"fn f(v: u8) -> u8 { if (v == u8(4)) { %s } else %s }\nfn main() -> unit { let x = f(u8(4)); assert(x == u8(4)); let y = f(u8(5)); unit }\n"%(b,i))
