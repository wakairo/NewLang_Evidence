import sys
def gen(w,d,kind):
    if kind=='id':
        s="fn f0(x: u8) -> u8 { x }\n"
        for i in range(1,d+1):
            b="x"
            for _ in range(w): b=f"f{i-1}({b})"
            s+=f"fn f{i}(x: u8) -> u8 {{ {b} }}\n"
    elif kind=='let':   # same args each time
        s="fn f0(x: usize) -> usize { if (x < usize(10)) { x } else { usize(10) } }\n"
        for i in range(1,d+1):
            s+=f"fn f{i}(x: usize) -> usize {{ "+"".join(f"let a{k} = f{i-1}(x); " for k in range(w))+f"if (a0 < usize(5)) {{ a{w-1} }} else {{ usize(5) }} }}\n"
    elif kind=='w':  # write through ref
        s="fn f0(r: ref<write, usize>) -> unit { store(r, usize(1)); }\n"
        for i in range(1,d+1):
            s+=f"fn f{i}(r: ref<write, usize>) -> unit {{ "+"".join(f"f{i-1}(r); " for k in range(w))+"}\n"
        return s+f"fn main() -> unit {{ let x = usize(0); f{d}(ref write x); assert(x == usize(1)); }}\n"
    v={"id":"u8(1)","let":"usize(1)"}[kind]
    return s+f"fn main() -> unit {{ let r = f{d}({v}); assert(r == {v}); }}\n"
if __name__=='__main__': print(gen(int(sys.argv[1]),int(sys.argv[2]),sys.argv[3] if len(sys.argv)>3 else 'id'),end='')
