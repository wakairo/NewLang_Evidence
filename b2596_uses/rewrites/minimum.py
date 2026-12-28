"""How a function is written decides whether its caller knows result <= argument (minimum of two numbers).
usage: minimum.py <newlangc> <workdir>"""
import sys; sys.path.insert(0,__file__.rsplit("/",2)[0])
from uses import *
ck=Checker(sys.argv[1],sys.argv[2])
V={
"original  if (a < b) {a} else {b}":"if (a < b) { a } else { b }",
"if (b <= a) {b} else {a}":"if (b <= a) { b } else { a }",
"early return of b, then a":"if (b <= a) { return b; } else { unit };\n a",
"early return of a, then b":"if (a < b) { return a; } else { unit };\n b",
"both arms return":"if (a < b) { return a; } else { return b; }",
"let r = if..; r":"let r = if (a < b) { a } else { b }; r",
"a - over":"let over = if (a > b) { a - b } else { T(0) };\n a - over",
}
for ty in("usize","u64"):
  for n,b in V.items():
    b=b.replace("T(",ty+"(")
    out=[]
    for c in("let d = b - m;","let d = a - m;","if (m <= b) { } else { let z = hv_u8() - u8(1); };"):
        s=f"unchecked extern(c) fn hv_u8() -> u8;\nfn m(a: {ty}, b: {ty}) -> {ty} {{ {b} }}\nfn f(a: {ty}, b: {ty}) -> unit {{ let m = m(a, b); {c} unit }}\n"
        s=s.replace("fn m(","fn pick(").replace("= m(a","= pick(a"); out.append(ck(s)[0] or ck(s)[1][-60:])
    print(ty,n,out)
