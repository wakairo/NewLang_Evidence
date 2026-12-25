import subprocess
P='''sum Slot { Empty, Full(u8), }
fn clear(p: ref<write,Slot>) -> unit { store(p, Slot::Empty); unit }
fn via(p: ref<write,Slot>) -> unit { clear(p); unit }
fn both(q: ref<read,u8>, p: ref<write,Slot>) -> u8 { clear(p); read(q) }
fn both_ok(q: ref<read,u8>, p: ref<write,Slot>) -> u8 { let v = read(q); clear(p); v }
fn main() -> unit {
    let s = Slot::Full(u8(7));
    let r = loan_write(s) { |w| %s };
    unit
}
'''
A='match w { Empty => { u8(0) }, Full(q) => { %s }, }'
C={'one-call bad':A%'clear(w); read(q)','one-call ok':A%'let v = read(q); clear(w); v','two-calls bad':A%'via(w); read(q)','two-calls ok':A%'let v = read(q); via(w); v','pass both bad':A%'both(q, w)','pass both, read first':A%'both_ok(q, w)','no payload use':'clear(w); u8(1)'}
for k,v in C.items():
    open('t.nl','w').write(P%v); r=subprocess.run(['./b/newlangc','t.nl'],capture_output=True,text=True)
    print(f'{k:24}',r.returncode,r.stderr.strip()[:150].replace('\n',' '))
