import sys; sys.argv=['x','b1']
exec(open('/tmp/lim.py').read().split("if __name__")[0])
INS="fn ins(on: bool, p: ptr<Node>, q: ptr<Node>, s: ref<read,LifetimeDomain>) -> unit { if (on) { link(p, Option<ptr<Node>>::Some(q), s); return unit; } else { unit }; link(p, Option<ptr<Node>>::None, s) }\n"
SW="fn swi(on: bool, p: ptr<Node>, q: ptr<Node>, s: ref<read,LifetimeDomain>) -> unit { if (on) { link(p, Option<ptr<Node>>::Some(q), s) } else { link(p, Option<ptr<Node>>::None, s) } }\n"
for nm,F in(('ins',INS),('swi',SW)):
  for k in (16,32,63,64,65,70):
    body="let pick = chance();\nloan_read(life) { |s| "+" ".join(f"{nm}(pick, p0, p1, s);" for _ in range(k))+" unit };\n"
    show(f'c{nm}{k}_BAD',prog(2,(body,FOLLOW),F,early=1)); show(f'c{nm}{k}',prog(2,(body,FOLLOW),F))
for k in (30,45,62,63,64,65,66):
    f="fn many(k: u8) -> u8 {\n"+"".join(f"if (k == u8({i})) {{ return u8({i}); }} else {{ unit }};\n" for i in range(k))+"k }\n"
    show(f'r{k}',HEAD+f+"fn main() -> unit { let n = many(count()); unit }\n")
