import sys,re
out=sys.argv[1]; src=open(sys.argv[2]).read(); g=open(sys.argv[3]).read()
# k rounds of conditional insert + remove of the same node, one after another; and k separate lists
a=g.index('if (c0)'); 
for k in (1,2,3,4,6,8):
    s=open(sys.argv[3]).read()
    ins=re.search(r'if \(c0\).*?;\n',s).group(0); rem='loan_read(d) { |z| remove(n0, z) };\n'
    fix='loan_read(d) { |z| let r = ref_from_ptr(write, n0, z); store(r@next, Option<ptr<Node>>::None); store(r@prev, Option<ptr<Node>>::None) };\n'
    s=s.replace(ins,(ins+rem+fix)*(k-1)+ins,1)
    open(f'{out}/rounds_{k}_ok.nl','w').write(s)
    s=open(sys.argv[3]).read(); s=s.replace('run(chance());','run(chance()); '*k,1); open(f'{out}/calls_{k}_ok.nl','w').write(s)
