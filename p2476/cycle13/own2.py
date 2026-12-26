from conv import *
import sys
B=sys.argv[1]
H='struct Pair { a: Allocation, s: Storage }\n'
M='fn main() -> unit { match try_allocate_one<u8>() { None => { unit }, Some(b) => { let OneBacking { allocation, raw } = b; let p = Pair { a: allocation, s: raw }; match try_allocate_one<u8>() { None => { let Pair { a, s } = p; deallocate(a, s); unit }, Some(c) => { let OneBacking { allocation, raw } = c; let r = Pair { a: allocation, s: raw }; let q = pick(usize(1) < usize(2), p, r); let Pair { a, s } = q; deallocate(a, s); unit }, } }, } }\n'
F={'ok drop the other':'let z = if (k) { { let Pair { a, s } = r; deallocate(a, s); unit }; p } else { { let Pair { a, s } = p; deallocate(a, s); unit }; r }; z',
'BAD leak':'let z = if (k) { p } else { { let Pair { a, s } = p; deallocate(a, s); unit }; r }; z',
'BAD freed one kept':'let z = if (k) { { let Pair { a, s } = p; deallocate(a, s); unit }; p } else { { let Pair { a, s } = p; deallocate(a, s); unit }; r }; z',
'BAD swapped':'let z = if (k) { let Pair { a, s } = p; let x = a; let y = s; let Pair { a, s } = r; deallocate(a, y); Pair { a: x, s: s } } else { { let Pair { a, s } = p; deallocate(a, s); unit }; r }; z'}
for k,b in F.items():
    f=f'fn pick(k: bool, p: Pair, r: Pair) -> Pair {{ {b} }}\n'
    print(k,'def',ch(H+f+'fn main() -> unit { unit }\n',B)[0][:40],'| call',[x[:40] for x in ch(H+f+M,B)])
