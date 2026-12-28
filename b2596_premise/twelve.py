"""The twelve refused places of the public test A: if the caller were written in Pank, could the check of today show the premise at the call?
usage: twelve.py <newlangc> <workdir>.  The caller of the page functions is a sketch by Track B; the callers of the two hex functions are the authors' own."""
import sys,subprocess,re
cc,wd=sys.argv[1:3]
def run(s):
    f=wd+"/q.nl"; s=re.sub(r"/\*\w+\*/","",s); open(f,"w").write("unchecked extern(c) fn hv_u8() -> u8;\n"+s); r=subprocess.run([cc,"--errors=one","--check",f],capture_output=True,text=True)
    m=(r.stdout+r.stderr).split("\n")[0].replace(f,""); return "shown" if r.returncode==0 else "not shown" if "INTEGER-ARITHMETIC-PRECISION" in m else "?? "+m[:170]
def q(p): return f"if ({p}) {{ unit }} else {{ let hv_z = hv_u8() - u8(1); unit }}; "
PAGE='''
fn pointer(data: span<read,u8>, slot: usize) -> usize {
    let n = len(data); assert(n >= usize(2)); let last = n - usize(2); assert(slot <= last);
    let hi = usize(read(element(data, slot))); let lo = usize(read(element(data, slot + usize(1)))); let up = hi * usize(256); up + lo
}
fn start_ok(pc: usize, first: usize, usable: usize) -> bool {
    if (usable >= usize(4)) { pc >= first && pc <= {usable - usize(4)} } else { false }
}
unchecked extern(c) fn cell_size(at: usize) -> usize;
fn place(data: span<write,u8>, slot: usize, end: usize, n: usize) -> usize { let r = if (n <= end) { end - n } else { usize(0) }; r }
fn compact(data: span<write,u8>, src: span<read,u8>, hdr: usize, cell_off: usize, count: usize, first: usize, usable: usize) -> bool {
    let size = len(data);
    if (size < usize(8) || size > usize(65536) || usable > size || usable < usize(4) || len(src) != size) { return false; } else { unit };
    if (hdr > size - usize(8) || count > usize(32768) || cell_off > size) { return false; } else { unit };
    let array = count * usize(2); let room = size - cell_off;
    if (array > room) { return false; } else { unit };
    let end = loop (i = usize(0), end = usable) {
        if (i >= count) { break end; } else { unit };
        /*A*/
        let twice = i * usize(2);
        let slot = cell_off + twice;
        /*B*/
        let pc = pointer(src, slot);
        /*GUARD*/
        /*C*/
        let n = cell_size(pc);
        if (n > usable - pc || n > end) { return false; } else { unit };
        let to = end - n;
        /*D*/
        if (to < first) { return false; } else { unit };
        continue(i + usize(1), to);
    };
    /*E*/
    end >= first
}
'''
IN="if (pc < first || pc > usable - usize(4)) { return false; } else { unit };"
CALL="if (!start_ok(pc, first, usable)) { return false; } else { unit };"
USE="if (pc > usable) { return false; } else { unit };"
def page(at,p,guard=IN,setup=""):
    s=PAGE.replace("/*GUARD*/",guard)
    return run(s.replace(f"/*{at}*/",setup+q(p)))
print("the sketch itself:",run(PAGE.replace("/*GUARD*/",IN)))
L=[("3  pc <= usable, the caller compared the numbers itself","C","pc <= usable",IN,""),
("3  pc <= usable, the caller asked start_ok()","C","pc <= usable",CALL,""),
("4  usable - pc fits in an i32","C","usable - pc <= usize(2147483647)",IN,""),
("5,8 usable >= 4","C","usable >= usize(4)",IN,""),
("6  hdr + 7 < len(data)","E","hdr <= size - usize(8)",IN,""),
("7  end <= 65535 (a page of 65536 bytes is allowed)","E","end <= usize(65535)",IN,""),
("7  end <= 65536","E","end <= usize(65536)",IN,""),
("9  slot + 1 < len(data)","B","slot <= size - usize(2)",IN,""),
("10 2 * index does not overflow","A","i <= usize(32768)",IN,""),
("11 slot + 2 <= len(data)","B","slot + usize(2) <= size",IN,"")]
for name,at,p,g,s in L: 
    r=page(at,p,g,s)
    if g is CALL and r.startswith("not"): r+=""
    print(f"{name:58} {r}")
s=PAGE.replace("/*GUARD*/",CALL).replace("if (n > usable - pc || n > end)","if (n > end)"); print("   the sketch with start_ok, without the subtraction:",run(s)); print("   3 again, with start_ok:",run(s.replace("/*C*/",q("pc <= usable"))))
print("12 the two lengths are equal:",run("fn f(d: span<write,u8>, s: span<read,u8>, at: usize, from: usize) -> unit { if (at > len(d) || from > len(s)) { return unit; } else { unit }; let a = len(d) - at; let b = len(s) - from; let n = if (a <= b) { a } else { b }; let x = subspan(d, at, n); let y = subspan(s, from, n); let lx = len(x); let ly = len(y); "+q("lx == ly")+"unit }\n"))
for k,div in enumerate([268435456,16777216,1048576,65536,4096,256,16,1]):
    print(f"25 digit < 16, call {k+1}:",run(f"fn f(value: u32) -> unit {{ let q7 = value / u32({div}); let d = q7 % u32(16); {q('d < u32(16)')}unit }}\n"))
print("36 n < 16, c / 16:",run("fn f(c: u8) -> unit { let n = c / u8(16); "+q("n < u8(16)")+"unit }\n")); print("36 n < 16, c % 16:",run("fn f(c: u8) -> unit { let n = c % u8(16); "+q("n < u8(16)")+"unit }\n"))
