import sys
out=sys.argv[1]
def w(n,s): open(f'{out}/{n}.nl','w').write(s)
for k in (16,32,33,34,48,63,64,65,66,100,200):
    w(f'calls_same_{k:03}_ok','fn g(n: usize) -> usize { if (n < usize(9)) { n + usize(1) } else { usize(0) } }\nfn main() -> unit {\n'+''.join(f' let x{i} = g(usize(0)); assert(x{i} == usize(1));\n' for i in range(k))+' unit }\n')
    w(f'ifs_unit_{k:03}_ok','fn f(n: usize) -> usize {\n'+''.join(f' if (n == usize({i+1})) {{ assert(n > usize(0)); }} else {{ }};\n' for i in range(k))+' n\n}\nfn main() -> unit { let x = f(usize(1)); assert(x == usize(1)); unit }\n')
    # the same number of ifs, but spread over helper functions of eight
    h=(k+7)//8
    w(f'ifs_split_{k:03}_ok',''.join(f'fn f{j}(n: usize) -> usize {{\n'+''.join(f' if (n == usize({j*8+i+1})) {{ return usize(7); }} else {{ unit }};\n' for i in range(8))+' usize(0)\n}\n' for j in range(h))+'fn main() -> unit {\n'+''.join(f' let x{j} = f{j}(usize({j*8+1})); assert(x{j} == usize(7));\n' for j in range(h))+' unit }\n')
