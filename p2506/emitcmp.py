"""python3 emitcmp.py COMPILER BASELINE FILES: does the baseline also accept and then refuse to emit?"""
import subprocess,sys,tempfile,os
MAIN=('fn main() -> unit { let a = Array<usize,4>{usize(2), usize(9), usize(0), usize(3)}; let b = Array<usize,2>{usize(1), usize(3)};\n'
 '    let n = loan_read(a) { |x| let i = read(element(array_span(x), usize(3))); read(element(array_span(x), if (i < usize(4)) { i } else { usize(0) })) };\n'
 '    let r = loan_read(a) { |x| loan_read(b) { |y| f(array_span(x), array_span(y), n, n, true) } }; unit }')
for f in sys.argv[3:]:
    t=open(f).read().replace('fn main() -> unit { unit }',MAIN)
    with tempfile.NamedTemporaryFile('w',suffix='.nl') as h:
        h.write(t);h.flush()
        r=[subprocess.run([c,*o,h.name],capture_output=True,text=True) for c in sys.argv[1:3] for o in (['--check'],[])]
        print(f,[x.returncode for x in r],r[2].stderr.split('error')[-1][:60].strip())
