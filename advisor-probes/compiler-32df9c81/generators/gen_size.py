"""Plain scalar code, no allocation: how long may one function or one program be?"""
import sys
out=sys.argv[1]
def w(n,s): open(f'{out}/{n}.nl','w').write(s)
for k in (8,16,24,28,30,32,40,48,64,96,128,256):
    w(f'lets_{k:03}_ok','fn f(n: usize) -> usize {\n'+''.join(f' let a{i} = if (n < usize({i+1})) {{ usize(1) }} else {{ usize(2) }};\n' for i in range(k))+f' a{k-1}\n}}\nfn main() -> unit {{ let x = f(usize(0)); assert(x == usize(1)); unit }}\n')
    w(f'consts_{k:03}_ok','fn f(n: usize) -> usize {\n'+''.join(f' let a{i} = usize({i+1});\n' for i in range(k))+f' a{k-1}\n}}\nfn main() -> unit {{ let x = f(usize(0)); assert(x == usize({k})); unit }}\n')
    w(f'fns_{k:03}_ok',''.join(f'fn f{i}(n: usize) -> usize {{ if (n < usize({i+1})) {{ usize(1) }} else {{ usize(2) }} }}\n' for i in range(k))+'fn main() -> unit {\n'+''.join(f' let x{i} = f{i}(usize(0)); assert(x{i} == usize(1));\n' for i in range(k))+' unit }\n')
    w(f'guards_{k:03}_ok','fn f(n: usize) -> usize {\n'+''.join(f' if (n == usize({i+1})) {{ return usize({i+7}); }} else {{ unit }};\n' for i in range(k))+f' usize(0)\n}}\nfn main() -> unit {{ let x = f(usize(1)); assert(x == usize(7)); unit }}\n')
    w(f'elseif_{k:03}_ok','fn f(n: usize) -> usize {\n '+' else '.join(f'if (n == usize({i+1})) {{ usize({i+7}) }}' for i in range(k))+f' else {{ usize(0) }}\n}}\nfn main() -> unit {{ let x = f(usize(1)); assert(x == usize(7)); unit }}\n')
