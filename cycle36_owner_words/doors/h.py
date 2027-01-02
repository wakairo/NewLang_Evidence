s=open('g.py').read()
i=s.index("def run(t,f"); exec(s[:i])
NB='/home/user/build/s2nb/newlangc'
D="struct Dd { r: ptr<N>, a: Allocation, d: LifetimeDomain, e: LifetimeDomain }\n"
U="let Own { r, a: y, d: z, n } = under(%s, u8(1), %s); Dd { r: r, a: y, d: %s, e: %s }"
def dd(k): return "{ "+(U%("g","d","z","e") if k==0 else U%("g","e","d","z"))+" }"
A=EX+D+"fn dom(g: OneBacking, d: LifetimeDomain, e: LifetimeDomain, c: bool) -> Dd { if (c) %s else %s }\n"%(dd(0),dd(1))
B=EX+D+"fn dom(g: OneBacking, d: LifetimeDomain, e: LifetimeDomain, c: bool) -> Dd { if (c) %s else { unit }; %s }\n"%(dd(0).replace("Dd {","return Dd {").replace("} }","}; }"),dd(1)[2:-2])
call="let t = dom(g, lifetime_domain(), lifetime_domain(), %s); let Dd { r, a, d, e } = t; finalize_domain({1}); let x = loan_exclusive_read({0}) {{ |w| destroy(r, w) }}; deallocate(a, erase_slot<N>(x)); finalize_domain({0})"
def cl(a,b): return call.replace('{1}',b).replace('{0}',a).replace('{{','{').replace('}}','}')
P={'expr_d':(A,alloc1(cl('d','e'))),'expr_e':(A,alloc1(cl('e','d'))),'exit_d':(B,alloc1(cl('d','e'))),'exit_e':(B,alloc1(cl('e','d'))),
 'one_way':(EX+D+"fn dom(g: OneBacking, d: LifetimeDomain, e: LifetimeDomain, c: bool) -> Dd %s\n"%dd(0),alloc1(cl('d','e')))}
exec(s[i:].replace('print(l, t','print(l, r.stderr[:200], t'))
