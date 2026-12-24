import mix2; from mix2 import *
import sys
f=F(*sys.argv[1:3])
D={}
for k in (1,3,4,5,8): D[f'k{k}']=prog(f,W2+("loan_read(life) { |s| mix(pick, a, b, s, usize(2), usize(1)) };\n")*k+T3,'abc')
if __name__=='__main__': go(D)
