import subprocess,re
s=open('/tmp/dg/base.nl').read()
# (name, kind, old, new): one habit of C at a time in an accepted program
M=[('paren','{ a + b } / usize(2)','(a + b) / usize(2)'),
('dot','read(seat@taken)','read(seat.taken)'),
('bare_number','if (n >= len(out))','if (n + 1 >= len(out))'),
('no_else','if (i >= len(seats)) { return false; } else { unit };','if (i >= len(seats)) { return false; }'),
('else_if','if (c < u8(48) || c > u8(57)) { return Option<usize>::None; } else { unit };','if (c < u8(48)) { return Option<usize>::None; } else if (c > u8(57)) { return Option<usize>::None; } else { unit };'),
('assign','store(seat@taken, true);','seat@taken = true;'),
('index','read(element(s, i)) == x','s[i] == x'),
('char',"count(in, u8(10))","count(in, '\\n')"),
('while','loop (i = usize(0), n = usize(0)) {','while (true) {'),
('let_mut','let hit = read(element(s, i)) == x;','let mut hit = read(element(s, i)) == x;'),
('no_unit_semi','if (read(seat@taken)) { return false; } else { unit };','if (read(seat@taken)) { return false; } else { unit }'),
('cast','usize(c - u8(48))','(usize)(c - u8(48))'),
('len_field','if (i >= len(seats))','if (i >= seats.len)'),
('return_tail','{ a + b } / usize(2)','return { a + b } / usize(2)'),
('mask','v * usize(10)','{ v & usize(255) } * usize(10)'),
('const','fn limit() -> usize { usize(1000000) }','const LIMIT: usize = 1000000;\nfn limit() -> usize { LIMIT }'),
('no_bound','    if (i >= len(seats)) { return false; } else { unit };\n',''),
('no_cap','        if (v > limit()) { return Option<usize>::None; } else { unit };\n',''),
('no_digit_check','if (c < u8(48) || c > u8(57))','if (c > u8(57))'),
('off_by_one','if (i >= len(seats))','if (i > len(seats))'),
('mid_nocap','if (a > limit() || b > limit())','if (a > limit())'),
('out_late','if (n >= len(out))','if (n > len(out))')]
for n,a,b in M:
    assert a in s,n
    f=f'/tmp/dg/{n}.nl'; open(f,'w').write(s.replace(a,b,1))
    p=subprocess.run(['/tmp/b_new/newlangc','--errors=some','--emit-c-library','/tmp/dg/o',f],capture_output=True,text=True)
    print(f'## {n} rc={p.returncode}: {b.strip()[:70]}'); print('\n'.join('   '+l.replace('/tmp/dg/','')[:260] for l in p.stderr.splitlines()[:6]))
