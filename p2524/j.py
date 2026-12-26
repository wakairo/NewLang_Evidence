import subprocess,sys
N=sys.argv[1]
def t(name,sig,body,arg):
    for main in ('fn main() -> unit { unit }', f'fn main() -> unit {{ {arg} }}'):
        open('q.nl','w').write(f'fn rd(n: usize) -> usize {{ n }}\nfn f({sig}) -> usize {{\n{body}\n}}\n{main}\n')
        q=subprocess.run([N,'--check','q.nl'],capture_output=True,text=True); print(name,'def' if 'unit { unit }' in main else 'call','ok' if not q.returncode else q.stderr[:90])
L='loan_write(b) { |y| f(array_span(y)) }'
A='let b = Array<u8,7>{'+', '.join(['u8(0)']*7)+'}; let r = '+L+'; unit'
g='let n = len(buf); assert(n <= usize(4294967295));'
loop=lambda b: g+' loop (h = usize(0)) { '+b+' }'
s='buf: span<write,u8>'
t('full',s,loop('let left = n - h; let get = if (left > usize(1073741824)) { usize(1073741824) } else { left }; let got = rd(get); assert(got <= get); let now = h + got; let w = u32(now); if (now < n) { continue(now); } else { break usize(w); }'),A)
t('noif',s,loop('let left = n - h; let got = rd(left); assert(got <= left); let now = h + got; let w = u32(now); if (now < n) { continue(now); } else { break usize(w); }'),A)
t('noloop',s+', h: usize',g+' assert(h <= n); let left = n - h; let got = rd(left); assert(got <= left); let now = h + got; let w = u32(now); usize(w)',A.replace('span(y))','span(y), usize(2))'))
t('unk',s+', h: usize, got: usize',g+' if (h <= n) { let left = n - h; if (got <= left) { let now = h + got; let w = u32(now); usize(w) } else { n } } else { n }',A.replace('span(y))','span(y), usize(2), usize(3))'))
t('direct',s,loop('if (h <= n) { let w = u32(h); if (h < n) { continue(h + usize(1)); } else { break usize(w); } } else { break n; }'),A)
t('direct<',s,loop('if (h < n) { let w = u32(h); continue(h + usize(1)); } else { break h; }'),A)
t('sum',s,loop('if (h < n) { let left = n - h; let got = rd(left); if (got <= left) { let now = h + got; let w = u32(now); continue(now); } else { break h; } } else { break h; }'),A)
t('sum-if',s,loop('if (h < n) { let left = n - h; let get = if (left > usize(5)) { usize(5) } else { left }; let got = rd(get); if (got <= get) { let now = h + got; let w = u32(now); continue(now); } else { break h; } } else { break h; }'),A)
