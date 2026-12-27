"""draft.py INSTRUMENTED_NEWLANGC: what the proofs of main a5341244 say about UNREACHABLE_DRAFT.md.
The item does not exist, so 'return DUMMY;' stands for it, and the instrument says whether its arm is dead."""
import os, subprocess, sys, tempfile
W = tempfile.mkdtemp(); M = '\nfn main() -> unit { unit }\n'
pick = 'fn pick(n: u8) -> u8 { let k = n % u8(3); if (k == u8(0)) { u8(10) } else { if (k == u8(1)) { u8(20) } else { if (k == u8(2)) { u8(30) } else { return u8(99); } } } }' + M
E = {  # name: (source, whether every arm that holds 99 is dead)
 'pick, n % 3': (pick, True),
 'pick, n % 4': (pick.replace('n % u8(3)', 'n % u8(4)'), False),
 'known variant': ('fn f() -> usize { let o = Option<usize>::Some(usize(4)); match o { None => { return usize(99); }, Some(x) => { x } } }' + M, True),
 'a <= b <= c, a > c': ('fn f(a: usize, b: usize, c: usize) -> usize { if (a <= b && b <= c) { if (a > c) { return usize(99); } else { c - a } } else { usize(0) } }' + M, True),
 'in a loop': ('fn f(n: usize) -> usize { loop (i = usize(0)) { if (i < n) { if (i >= n) { return usize(99); } else { unit }; continue(i + usize(1)); } else { break i; } } }' + M, True),
 'rest(5, 2)': ('fn rest(n: usize, at: usize) -> usize { if (at > n) { return usize(99); } else { n - at } }\nfn main() -> unit { let r = rest(usize(5), usize(2)); assert(r == usize(3)) }\n', False),
 'stale': ('fn f(r: ref<write,u8>) -> u8 { if (read(r) < u8(3)) { store(r, u8(9)); if (read(r) > u8(5)) { return u8(99); } else { u8(1) } } else { u8(0) } }' + M, False),
 'signed a < b, a > b, a == b': ('fn f(a: i32, b: i32) -> u8 { if (a < b) { u8(1) } else { if (a > b) { u8(2) } else { if (a == b) { u8(3) } else { return u8(99); } } } }' + M, False),
 # The draft refuses these four; the definition check of main alone says 'never comes'.
 'same(p, p), main alone': ('fn f(a: ref<write,u8>, b: ref<write,u8>) -> u8 { store(a, u8(1)); store(b, u8(9)); let k = read(a); if (k == u8(9)) { return u8(99); } else { u8(1) } }\nfn main() -> unit { let x = u8(1); let r = loan_write(x) { |p| f(p, p) }; assert(r == u8(1)) }\n', True),
 'the assert of clamp, main alone': ('fn clamp(n: usize) -> usize { assert(n < usize(5)); n }\nfn g(n: usize) -> u8 { let k = clamp(n); if (k >= usize(5)) { return u8(99); } else { u8(1) } }' + M, True),
 'field(p, p), main alone': ('struct Two { x: u8 }\nfn f(p: ref<write,Two>, q: ref<write,Two>) -> u8 { let a = p@x; let b = q@x; store(a, u8(1)); store(b, u8(9)); let k = read(a); if (k == u8(9)) { return u8(99); } else { u8(1) } }' + M, True),
 'minus, main alone': ('fn f(a: usize, b: usize) -> u8 { assert(b <= a); let k = a - b; if (k > a) { return u8(99); } else { u8(1) } }' + M, True),
}
bad = 0
for n, (s, want) in E.items():
    open(W + '/x.nl', 'w').write(s)
    r = subprocess.run([sys.argv[1], '--check', W + '/x.nl'], capture_output=True, text=True, env=dict(os.environ, DEAD_ARMS='1'))
    seen = [l.split(' ', 9) for l in r.stderr.splitlines() if l.startswith('ARM def')]
    low = [l for l in seen if '(99)' in l[9]]; inner = min(int(l[4]) - int(l[3]) for l in low)
    arm = [l for l in low if int(l[4]) - int(l[3]) == inner]
    if arm[0][2] == 'if':
        text = arm[0][9]; one = '1' if '(99)' in text.split('} else {')[-1] else '0'; arm = [l for l in arm if l[5] == one]
    dead = all(l[6] != 'live' for l in arm); bad += dead != want or r.returncode != 0
    print(f'{n}: {"never comes" if dead else "not shown"}{"" if dead == want else "  UNEXPECTED"}')
s = 'fn f(s: span<read,u8>, a: usize) -> u8 { if (a < usize(5)) { if (a > usize(9)) { let x = read(element(s, usize(7))); return x; } else { u8(1) } } else { u8(2) } }' + M
open(W + '/x.nl', 'w').write(s); r = subprocess.run([sys.argv[1], '--check', W + '/x.nl'], capture_output=True, text=True)
print('inside:', 'refused' if 'SPAN-ELEMENT-BOUNDS' in r.stderr else 'UNEXPECTED'); bad += 'SPAN-ELEMENT-BOUNDS' not in r.stderr
sys.exit(bad)
