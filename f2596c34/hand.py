import subprocess,json,re
t=open('/tmp/mm/hand.nl').read(); head=t[:t.index('fn plain')]
FN='''fn whole(c: Claim) -> Claim { c }
fn through(c: Claim) -> Claim { let p = loan_read(c) { |r| read(r@root) }; let Claim { root, room, rule, tag } = c; loan_read(rule) { |s| let q = ref_from_ptr(write, p, s); store(q@seal, u8(7)) }; Claim { root: root, room: room, rule: rule, tag: tag } }
fn same2(c: Claim, d: Claim, p: bool) -> Claim { if (p) { let z = end(d); c } else { let z = end(c); d } }
fn same3(c: Claim, p: bool) -> Claim { if (p) { return c; } else { unit }; c }
fn part(c: Claim, p: bool) -> Claim { if (p) { c } else { let Claim { root, room, rule, tag } = c; Claim { root: root, room: room, rule: rule, tag: u8(1) } } }
fn inplace(c: Claim) -> Claim { let d = c; loan_write(d) { |r| store(r@tag, u8(9)) }; d }
fn inplace2(c: Claim, p: bool) -> Claim { let d = c; if (p) { loan_write(d) { |r| store(r@tag, u8(9)) } } else { unit }; d }
fn viaref(c: Claim) -> Claim { let d = c; loan_write(d) { |r| setit(r) }; d }
fn rep(c: Claim, t: u8) -> Claim { let d = c; let o = loan_write(d) { |r| replace(r@tag, t) }; d }
fn lp(c: Claim) -> Claim { loop (k = c, i = u8(0)) { if (i < u8(3)) { continue(k, i + u8(1)); } else { break k; } } }
fn lp2(c: Claim) -> Claim { loop (k = c, i = u8(0)) { if (i < u8(3)) { continue(inplace(k), i + u8(1)); } else { break k; } } }
fn outdom(p: ptr<Letter>, c: Claim, rule: ref<read,u8>) -> Claim { c }'''.split('\n')
H={'end':'fn end(c: Claim) -> u8 { let Claim { root, room, rule, tag } = c; let empty = loan_exclusive_read(rule) { |e| destroy(root, e) }; let raw = erase_slot<Letter>(empty); finalize_domain(rule); deallocate(room, raw); tag }\n','setit':'fn setit(r: ref<write,Claim>) -> unit { store(r@tag, u8(3)) }\n','inplace':FN[5]+'\n'}
for f in FN:
    n=re.match(r'fn (\w+)',f)[1]; src=head+''.join(h for k,h in H.items() if k+'(' in f and k!=n)+f+'\n'; open('/tmp/mm/h.nl','w').write(src)
    r=subprocess.run(['/tmp/c/un-dbg/newlangc','--audit-summaries','/tmp/mm/h.nl'],capture_output=True,text=True)
    print(n,r.returncode,r.stderr[:160].strip(),[(x['unused'],x['relations']) for x in map(json.loads,r.stdout.splitlines()) if x.get('function')==n])
