L=[l.split() for l in open('/tmp/p/norm.txt')]
R=[r for r in L if len(r)==9]; print(len(L),len(R))
print('verdict',sum(r[0]!=r[4] for r in R),'words',sum(r[1]!=r[5] for r in R),'C',sum(r[2]!=r[6] for r in R),'wroteC',sum(r[2]!='-' for r in R),'ok',sum(r[0]=='0' for r in R))
print('ms',sum(int(r[3]) for r in R),sum(int(r[7]) for r in R))
b=[(int(r[7]),int(r[3]),r[8][-60:]) for r in R if int(r[7])>200 and int(r[7])>1.2*int(r[3])]; print(len(b),sorted(b)[-8:])
for r in [r for r in R if r[0]!=r[4] or r[1]!=r[5] or r[2]!=r[6]][:12]: print(r)
