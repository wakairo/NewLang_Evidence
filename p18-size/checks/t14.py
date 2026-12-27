exec(open('/tmp/p18/t13.py').read().split("del A[")[0])
def D(e): return TX+'fn h(t: ref<read,Text>) -> usize { let n = len(array_span(t@data)); '+e+' }'
c='let r = loan_read(t) { |x| h(x) };'+IX
A={e:(D(e),hp(3,c),hp(9,c)) for e in ('n / usize(1)','n + usize(0)','n % usize(16)','if (n < usize(8)) { n } else { n }','if (usize(1) <= n) { n - usize(1) } else { usize(0) }','let m = n; m * usize(1)')}
exec(open('/tmp/p18/t13.py').read().split("if __name__=='__main__':\n")[1].replace('\n  ','\n')[2:])
