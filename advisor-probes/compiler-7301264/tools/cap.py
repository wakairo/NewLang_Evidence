import subprocess,re
CAP='usize(9223372036854775807)'
def t(n,s,*r):
    for a,b in r:
        assert a in s,(n,a); s=s.replace(a,b,1)
    open(f'/tmp/w/var/{n}.nl','w').write(s); q=subprocess.run(['/tmp/b-7301264/newlangc','--check',f'/tmp/w/var/{n}.nl'],capture_output=True,text=True,timeout=60); m=re.search(r'nl:(\d+:\d+).*?\[([A-Z0-9-]+)\]',q.stderr); print(n,'OK' if q.returncode==0 else m.groups())
def g(x,ret): return f'    if (len({x}) > {CAP}) {{ return {ret}; }} else {{ unit }};\n'
def after(s,sig,line): return (sig, sig+'\n'+line.rstrip('\n'))
R=lambda n:open(f'/tmp/w/r40/{n}.nl').read(); N=lambda n:open(f'/tmp/w/new/{n}.nl').read(); V=lambda n:open(f'/tmp/w/var/{n}.nl').read()
s=V('count_start1'); t('cap_count1',s,('usize { loop','usize {'+g('s','usize(0)')+' loop'))
s=N('csv'); t('cap_csv',s,after(s,'fn shape(s: span<read,u8>) -> Shape {',g('s','Shape { rows: usize(0), widest: usize(0) }')))
s=N('ring').replace('break u32(sum);','break sum;').replace('-> u32 {\n    let r','-> m32 {\n    let r')
t('ring_type',s); t('cap_ring',s,('    let head = read(r@head); let count = read(r@count);\n    if (count >= len(room)','    let head = read(r@head); let count = read(r@count);\n'+g('room','false')+'    if (count >= len(room)'))
s=N('merge'); t('cap_merge',s,('    if (len(a) > len(out))',g('out','false')+'    if (len(a) > len(out))'))
t('cap_bsearch',N('bsearch'),('usize {\n    loop','usize {\n'+g('a','usize(0)')+'    loop'))
s=R('S30'); sig=re.search(r'fn rejoin\(.*\{',s)[0]; t('cap_S30',s,after(s,sig,g('line','Option<usize>::None')))
s=R('L06'); t('cap_L06',s,after(s,'fn count_lines(text: span<read,u8>) -> usize {',g('text','usize(0)')))
t('cap_L06_both',V('cap_L06'),('if (lo < hi) {','if (lo < hi && hi <= len(lines)) {'))
s=R('S05'); t('S05_u32',s)
t('S23_g',R('S23').replace('if (lo < hi) {','if (lo < hi && hi <= len(values)) {'))
