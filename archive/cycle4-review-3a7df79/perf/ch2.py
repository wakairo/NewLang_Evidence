exec(open('ch.py').read().split('L="loop')[0])
for d in(1,2,3,4,5):
    n=9; v=''.join(f"let v{j} = u8({j}); " for j in range(n)); sh=''.join(f"let t{j} = v{j}; " for j in range(n))+''.join(f"loan_write(v{(j+1)%n}) {{ |r| store(r, t{j}) }}; " for j in range(n-1))+"loan_write(v0) { |r| store(r, x) }; "
    s="fn g0(x: u8, k: usize) -> u8 { x }\n"
    for j in range(1,d+1): s+=f"fn g{j}(x: u8, k: usize) -> u8 {{ {v}loop (i = usize(0)) {{ if (i < k) {{ {sh} let q = g{j-1}(v8, k); q; continue(i + usize(1)); }} else {{ break unit; }} }}; v8 }}\n"
    s+=f"fn main() -> unit {{ let z = g{d}(u8(3), usize(2)); unit }}\n"; t(s,'shift%d'%d)
