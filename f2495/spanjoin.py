# 選んだ範囲、loop が運ぶ範囲の長さと、選んだ範囲越しの書込み。範囲の引数・Option の範囲で新しく起きる形の、局所での近い形。
import os,sys,re; from lib import *
NC=os.environ.get('COMPILER',F)
XS="let xs = Array<u8,4>{u8(1), u8(2), u8(3), u8(4)}; let g = loan_read(xs) { |x| read(element(array_span(x), %s)) };"
CH="fn chance() -> bool { match try_allocate_one<u8>() { None => { false }, Some(b) => { let OneBacking { allocation, raw } = b; deallocate(allocation, raw); true }, } }\n"
A="let a = Array<usize,4>{usize(1), usize(2), usize(3), usize(0)}; let b = Array<usize,2>{usize(1), usize(2)}; let c = chance();\n"
two=lambda t:CH+"fn main() -> unit {\n"+A+"loan_write(a) { |r| loan_write(b) { |q| let s = array_span(r); let t = array_span(q); "+t+" unit } };\nunit }\n"
ARR=CH+"fn ln(p: ref<write,Array<usize,4>>, q: ref<write,Array<usize,4>>, on: bool) -> u8 { let s = array_span(p); let t = array_span(q); let u = if (on) { s } else { t }; let k = read(element(s, usize(0))); assert(k < usize(4)); store(element(u, usize(0)), usize(99)); "+XS+" g }\nfn main() -> unit {\nlet a = Array<usize,4>{usize(1), usize(2), usize(3), usize(0)}; let b = Array<usize,4>{usize(1), usize(2), usize(3), usize(0)}; let c = chance(); loan_write(a) { |r| loan_write(b) { |q| let g = ln(r, q, c); unit } };\nunit }\n"
C={'join-len/ok':two("let u = if (c) { s } else { t }; let k = read(element(u, usize(1)));"),'join-len/bad':two("let u = if (c) { s } else { t }; let k = read(element(u, usize(3)));"),
'join-len-rev/bad':two("let u = if (c) { t } else { s }; let k = read(element(u, usize(3)));"),
'join-test/ok':two("let u = if (c) { s } else { t }; if (usize(3) < len(u)) { let k = read(element(u, usize(3))); unit } else { unit };"),
'join-test/bad':two("let u = if (c) { s } else { t }; if (usize(3) < len(s)) { let k = read(element(u, usize(3))); unit } else { unit };"),
'join-store/ok':ARR%'k','join-store/bad':ARR%'read(element(s, usize(0)))',
'join-option/ok':two("let u = if (c) { Option<span<write,usize>>::Some(t) } else { Option<span<write,usize>>::None }; match u { None => { unit }, Some(w) => { let k = read(element(w, usize(1))); unit }, };"),
'loop-span/ok':two("loop (u = s) { if (usize(1) < len(u)) { let k = read(element(u, usize(1))); let n = len(u); continue(subspan(u, usize(1), n - usize(1))); } else { break(unit); } };"),
'loop-span/bad':two("loop (u = s) { let k = read(element(u, usize(3))); if (usize(1) < len(u)) { let n = len(u); continue(subspan(u, usize(1), n - usize(1))); } else { break(unit); } };"),
}
for n,s in C.items():
    p='/tmp/w/r/sj.nl'; open(p,'w').write(s); r=run([NC,'--check',p]); print(n,'|','OK' if not r.returncode else diag(r),flush=True)
