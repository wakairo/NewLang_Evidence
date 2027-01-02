s=open('gen.py').read(); i=s.index("P={"); j=s.index("for n,v in P.items():"); exec(s[:i])
Z="let v = loan_read(d) { |t| let y = ref_from_ptr(read, z, t); read(y@k) }; "
def two(k,a,b): return "fn f(%s) -> unit { %smatch n { None => { %s }, Some(z) => { %s%s }, } }\n"%(A,GET.replace("load(","read("),both,Z if k else "",b)
ezb=e('r','a')+e('z','b','y')+"finalize_domain(d)"
IN=lambda b,k:GET.replace("load(","read(")+"match n { None => { "+both+" }, Some(z) => { "+(Z if k else "")+b+" }, }"
L2="loan_read(d) { |t| let w = ref_from_ptr(read, r, t); read(w@next) }"
P={}
for l,lk in (('S',SOME),('N',NO)):
  for k in (0,1):
    P[f'{l}{k}_inq']=("",IN(both,k),lk)
    P[f'{l}{k}_splitq']=(two(k,0,both),"f(r, q, a, b, d)",lk)
    P[f'{l}{k}_inz']=("",IN(ezb,k),lk)
    P[f'{l}{k}_splitz']=(two(k,0,ezb),"f(r, q, a, b, d)",lk)
    P[f'{l}{k}_endz']=("fn g(r: ptr<N>, z: ptr<N>, a: Allocation, b: Allocation, d: LifetimeDomain) -> unit { "+ezb+" }\nfn f(%s) -> unit { %smatch n { None => { %s }, Some(z) => { g(r, z, a, b, d) }, } }\n"%(A,GET.replace("load(","read("),both),"f(r, q, a, b, d)",lk)
    P[f'{l}{k}_early']=("fn f(%s) -> u8 { %smatch n { None => { unit }, Some(z) => { %s%s; return u8(1); }, }; %s; u8(2) }\n"%(A,GET.replace("load(","read("),Z,both,both),"let z = f(r, q, a, b, d); unit",lk)
exec(s[j:])
