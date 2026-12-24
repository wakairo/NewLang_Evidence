import sys
out=sys.argv[1]; src=open(sys.argv[2]).read()
def w(n,s): open(f'{out}/{n}.nl','w').write(s)
import re
for k in (4,5,6):
    base=src.replace('run(chance());','run(chance()); '*k,1); w(f'calls_{k}_ok',base)
    # control: choice always taken / never taken, same amount of code
    ins=re.search(r'if \(c0\).*?;\n',src).group(0)
    w(f'nochoice_{k}_ok',base.replace(ins,'loan_read(d) { |z| insert_after(n0, head, z) };\n',1))
    # control: the choice changes only a payload, not a link
    w(f'valueonly_{k}_ok',base.replace(ins,'loan_read(d) { |z| insert_after(n0, head, z) }; if (c0) { loan_read(d) { |z| let r = ref_from_ptr(write, n0, z); store(r@payload, u8(9)) } } else { unit };\n',1))
