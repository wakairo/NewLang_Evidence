"""What a Return in a loop wrote through a parameter reaches the caller, and nothing more."""
import subprocess,sys,re
N="sum Num { At(usize), Missing, }\n"
def P(kind, w):
    f={"ret":"fn find(c: ref<write,usize>, n: usize) -> Num { loop (i = usize(0)) { if (i < n) { if (i == usize(1)) { store(c, usize(%s)); return Num::At(i); } else { unit }; continue(i + usize(1)); } else { break unit; } }; Num::Missing }"%w,
       "brk":"fn find(c: ref<write,usize>, n: usize) -> Num { loop (i = usize(0)) { if (i < n) { if (i == usize(1)) { store(c, usize(%s)); break Num::At(i); } else { unit }; continue(i + usize(1)); } else { break Num::Missing; } } }"%w,
       "fall":"fn find(c: ref<write,usize>, n: usize) -> Num { if (usize(1) < n) { store(c, usize(%s)); Num::At(usize(1)) } else { Num::Missing } }"%w}[kind]
    return N+f+"""
fn go(s: span<read,u8>, n: usize) -> u8 { if (len(s) < usize(5)) { return u8(0); } else { unit }; let c = usize(2); let r = loan_write(c) { |w| find(w, n) }; let v = read(element(s, c)); match r { At(k) => { v }, Missing => { v }, } }
fn run(n: usize, want: usize) -> unit { let c = usize(2); let r = loan_write(c) { |w| find(w, n) }; assert(c == want) }
fn main() -> unit { run(usize(0), usize(2)); run(usize(1), usize(2)); run(usize(3), usize(%s)) }
""" % w
for cc in ("m16","e2"):
    for k in ("ret","brk","fall"):
        for w in ("4","9"):
            open("t.nl","w").write(P(k,w)); q=subprocess.run([f"../{cc}/newlangc","--check","t.nl"],capture_output=True,text=True); x=""
            if not q.returncode:
                c=subprocess.run([f"../{cc}/newlangc","t.nl"],capture_output=True,text=True); open("t.c","w").write(c.stdout); subprocess.run("gcc-14 -O1 t.c -o t.x",shell=True); x=subprocess.run("./t.x").returncode
            print(cc,k,w,q.returncode,q.stderr[:140].strip(),x)
