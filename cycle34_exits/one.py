import sys; A=sys.argv; sys.argv=['x']; sys.path.insert(0,'/home/user/c34')
import carry
for i in A[1:]: open(f'/tmp/c{i}.nl','w').write(carry.make(int(i),'ptr')[0])
