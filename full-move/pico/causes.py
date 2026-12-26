"""causes.py NEWLANGC PICOTEST: two questions about p2.nl (it is not changed).
1. Which branches stand for what can not happen? Each is made an assert here, and the
   tests must not stop. Without the branch the compiler refuses; it says where.
2. What do the entry, these branches and the code that GCC makes of it cost?"""
import re, subprocess, sys, tempfile, os
N, P = sys.argv[1:]; H = os.path.dirname(os.path.abspath(__file__)); W = tempfile.mkdtemp()
S = open(f'{H}/p2.nl').read()
B = {  # name: (as it is, as an assert, without it)
 'trim_end: end > len': ('if (end > len(b)) { return end; } else { unit };', 'let lt = len(b); assert(end <= lt);', ''),
 'text_end: start > len': ('if (start > len(b)) { return start; } else { unit };', 'let ls = len(b); assert(start <= ls);', ''),
 'text_end: run > the rest': ('if (run > { len(b) - start }) { return start; } else { unit };', 'let lr = len(b) - start; assert(run <= lr);', ''),
 'status_code: at >= len': ('if (at >= n) { return Step::Partial; } else { unit };\n    // One character more than the digits', 'assert(at < n);\n    // One character more than the digits', '// One character more than the digits'),
 'size: start > end': ('{ if (start <= end) { end - start } else { usize(0) } }', '{ assert(start <= end); end - start }', '{ end - start }'),
 'move_down: src > len': ('if (dst >= src || src > len(b)) { return unit; } else { unit };', 'let lm = len(b); assert(src <= lm); if (dst >= src) { return unit; } else { unit };', 'if (dst >= src) { return unit; } else { unit };'),
 'move_down: n > the rest': ('let k = if (n < room) { n } else { room };', 'assert(n <= room); let k = n;', 'let k = n;'),
 'stop: src > len': ('let left_over = if (src < len(b)) { len(b) - src } else { usize(0) };', 'let lo = len(b); assert(src <= lo); let left_over = lo - src;', 'let left_over = len(b) - src;'),
 'phr_decode_pk: dst > src': ('if (dst > src) { return i32(-1); } else { unit };', 'assert(dst <= src);', ''),
 'chunk_size: 16 times the value does not fit': ('if (n >= u8(16) || l >= usize(1152921504606846976)) { return Digits::WrongAt(at); } else { unit };', 'if (n >= u8(16)) { return Digits::WrongAt(at); } else { unit }; assert(l < usize(1152921504606846976));', 'if (n >= u8(16)) { return Digits::WrongAt(at); } else { unit };'),
}
def sh(*a): return subprocess.run(a, capture_output=True, text=True)
def make(s, d, *o):
    os.makedirs(d, exist_ok=True); open(d + '/x.nl', 'w').write(s)
    r = sh(N, *o, '--emit-c-library', d + '/pank', d + '/x.nl', '--c-header', H + '/phr_out.h')
    open(d + '/lib.c', 'w').write(f'#include "{H}/entry_p2.c"\n#include "pank.c"\n#include "pank_extern.c"\n')
    return r.returncode, r.stderr.strip().replace(d, '')[:150]
allof = S
for n, (a, b, c) in B.items():
    assert S.count(a) == 1, n
    code, e = make(S.replace(a, c), W + '/without'); print(f'{n} | without it: {"accepted" if code == 0 else e}', flush=True)
    allof = allof.replace(a, b)
code, e = make(allof, W + '/asserts'); assert code == 0, e
F = ['-std=gnu17', '-w', '-I' + H, '-I' + H + '/upstream']
for cc in ['gcc-14', 'clang']:
    r = sh(cc, *F, '-O3', '-I' + W + '/asserts', H + '/compare.c', H + '/original.c', W + '/asserts/lib.c', '-o', W + '/c'); assert r.returncode == 0, r.stderr
    r = sh(W + '/c'); print('all as asserts', cc, 'exit', r.returncode, (r.stdout + r.stderr).strip()[-140:], flush=True)
make(allof, W + '/nobranch', '--contracts=assume'); make(S, W + '/now')
s = open(W + '/now/pank.c').read()
noentry = re.sub(r'\n +if \((?:[^;{}]|\n)*?\)\n +nl_refuse\([^;]*;', '', s)
os.makedirs(W + '/noentry', exist_ok=True); sh('cp', '-r', W + '/now/.', W + '/noentry'); open(W + '/noentry/pank.c', 'w').write(noentry)
s = open(W + '/nobranch/pank.c').read(); sh('cp', '-r', W + '/nobranch', W + '/neither'); open(W + '/neither/pank.c', 'w').write(re.sub(r'\n +if \((?:[^;{}]|\n)*?\)\n +nl_refuse\([^;]*;', '', s))
INL = ['-finline-limit=2000', '--param', 'inline-unit-growth=300', '--param', 'max-inline-insns-auto=300']
runs = [('now', 'as it is', []), ('noentry', 'no tests at the entry', []), ('nobranch', 'no such branches', []), ('neither', 'neither', [])]
gcc = [('now', 'as it is, more inlined', INL), ('now', 'as it is, no vectors', ['-fno-tree-vectorize', '-fno-tree-slp-vectorize']), ('neither', 'neither, more inlined', INL)]
for cc in ['gcc-14', 'clang']:
    exe = []
    for i, (d, n, o) in enumerate(runs + (gcc if cc != 'clang' else [])):
        sh(cc, *F, '-O3', *o, '-I' + W + '/' + d, '-c', W + '/' + d + '/lib.c', '-o', W + '/l.o'); x = f'{W}/s{i}'
        r = sh(cc, *F, '-O3', H + '/speed.c', H + '/original.c', W + '/l.o', '-o', x); assert r.returncode == 0, r.stderr; exe.append((n, x, []))
    for _ in range(7):
        for n, x, got in exe: got.append([float(v) for v in re.findall(r'([\d.]+) \(C', sh(x).stdout)])
    for n, x, got in exe: print(cc, '|', n, '|', ' '.join(f'{sorted(v)[3]:.2f}' for v in zip(*got)), '| lowest to highest', ' '.join(f'{min(v):.2f}-{max(v):.2f}' for v in zip(*got)), flush=True)
