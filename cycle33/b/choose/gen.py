import subprocess,sys
import os; R=os.environ.get("EVIDENCE","."); P="6b9fd44a13874f5654ba20592d5c6a1d2b59804d:advisor-probes/compiler-e1cfa160/runtime-choice-then-use/"
BODY="let x = close_letter(%s); %s"
for k in("own","heap"):
    s=subprocess.run(["git","-C",R,"show",P+k+"/v0_immediate_close.nl"],capture_output=True,text=True).stdout
    head=s[:s.index("fn other(")]
    choose="fn choose(a: Cabinet, b: Cabinet, p: bool) -> Cabinet { if (p) { let x = close_letter(b); a } else { let y = close_letter(a); b } }\n"
    inline="let k = if (i < u8(3)) { let x = close_letter(b); a } else { let y = close_letter(a); b };"
    call="let k = choose(a, b, i < u8(3));"
    wrap=lambda l:"export(c) fn go(i: u8) -> u8 { let a = open_letter(u8(5)); let b = open_letter(u8(6)); "+l+" close_letter(k) }\n"
    for n,t in(("before",head+wrap(inline)),("after",head+choose+wrap(call)),("only",head+choose+"fn main() -> unit { unit }\n")):
        open(f"{k}-{n}.nl","w").write(t)
