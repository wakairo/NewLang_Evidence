"""99 failures of the in-loan rewrite, against scratch compilers with one gate removed (patches/).
usage: ninety.py LIST BUILDDIR(main) BUILDDIR(X1) BUILDDIR(X2) BUILDDIR(X3), from a NewLang_Compiler checkout"""
import concurrent.futures as cf, re, subprocess as s, sys
def st(n, f):
    for a, k in ((['--check'], 'CHECK'), ([], 'C17')):
        r = s.run([n, *a, f], capture_output=True, text=True, errors='replace')
        if r.returncode: return k + ':' + re.search(r'\[([\w-]+)\]', r.stderr)[1]
    return 'ok'
L = [l.split()[1:3] for l in open(sys.argv[1]) if l.startswith('RIGHT-FAILS')]
B = [b + '/newlangc' for b in sys.argv[2:6]]
def row(l): return l[:1] + [st(B[0], l[1]), st(B[1], l[1]), st(B[3], l[1]), st(B[2], l[0])]
print('path\tin-loan\tin-loan X1\tin-loan X3\toriginal X2')
with cf.ThreadPoolExecutor(4) as p:
    for r in sorted(p.map(row, L)): print('\t'.join(r))
