"""check.py NEWLANGC: every example of GUIDE.md is accepted (all of them as one program), and
what the guide says is refused is refused with the diagnostic it names (refused/*.nl)."""
import glob, os, re, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__)); N = sys.argv[1]
def check(s):
    with tempfile.NamedTemporaryFile('w', suffix='.nl') as f:
        f.write(s); f.flush(); r = subprocess.run([N, '--check', f.name], capture_output=True, text=True)
    return 'ACCEPTED' if r.returncode == 0 else r.stderr.split('error', 1)[1].split('\n')[0]
code = '\n'.join(re.findall(r'```pank\n(.*?)```', open(f'{H}/GUIDE.md').read(), re.S))
bad = check(code) != 'ACCEPTED'; print('the examples of the guide:', check(code))
for p in sorted(glob.glob(f'{H}/refused/*.nl')):
    s = open(p).read(); want = s.split('\n')[0].split()[1]; got = check(code + s)
    ok = (got == 'ACCEPTED') if want == 'ACCEPTED' else want in got
    bad |= not ok; print('as said' if ok else 'NOT AS SAID', os.path.basename(p), '|', got[:120])
sys.exit(bad)
