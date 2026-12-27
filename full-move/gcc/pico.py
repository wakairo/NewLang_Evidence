"""pico.py time|check NEWLANGC C1 GCCS [COMPILER...]: the C that the compiler makes of ../pico/p2.nl,
changed one thing at a time, and p2.nl written by hand in C (hand.c), changed towards C1.
C1: the folder of the tidied picohttpparser.c. GCCS: the folder of get_gcc.py.
time: at -O3, to C1. The least of five runs, the median of four layouts (least and most).
check: every version against the original with ../pico/compare.c, at -O3 and with the sanitizers."""
import collections, pathlib, re, statistics, subprocess, sys, tempfile
H = pathlib.Path(__file__).resolve().parent; P = H.parent / 'pico'; WHAT, N, C1, G = sys.argv[1:5]; W = pathlib.Path(tempfile.mkdtemp())
C1 = pathlib.Path(C1).resolve(); G = pathlib.Path(G).resolve() / 'usr/bin'
CC = {'gcc-14': 'gcc-14', 'gcc-15': G / 'x86_64-linux-gnu-gcc-15', 'gcc-16': G / 'x86_64-linux-gnu-gcc-16', 'clang': 'clang'}
LAYOUTS = ['', '-falign-functions=64', '-falign-functions=32 -falign-loops=32', '-falign-functions=64 -falign-loops=64']
def sh(*a):
    r = subprocess.run([str(x) for x in a], capture_output=True, text=True); assert r.returncode == 0, (a, r.stdout[-300:], r.stderr[:900]); return r.stdout
def gen(src, *o):
    (W / 'x.nl').write_text(src); sh(N, *o, '--emit-c-library', W / 'pank', W / 'x.nl', '--c-header', P / 'phr_out.h'); return (W / 'pank.c').read_text()
SRC = (P / 'p2.nl').read_text(); BASE = gen(SRC); HEAD, EXT = (W / 'pank.h').read_text(), (W / 'pank_extern.c').read_text()
ten = {}; t = (P / 'causes.py').read_text(); exec(t[t.index('B = {'):t.index('def sh(')], ten)
for a, b, _ in ten['B'].values(): SRC = SRC.replace(a, b)
NOBR = gen(SRC, '--contracts=assume')
FN = r'(?m)^static ((?:int32_t|uint8_t|_Bool|void|size_t|nl_type_\d+) nl_fn_\d+\()'
def sub(p, r, t, least=1):
    t, n = re.subn(p, r, t); assert n >= least, (p, n); return t
def keyword(t): return sub(FN, r'static inline \1', t, 40)
def forced(t): return sub(FN, r'static inline __attribute__((always_inline)) \1', t, 40)
def tests(t): return sub(r'\n +if \((?:[^;{}]|\n)*?\)\n +nl_refuse\([^;]*;', '', t, 6)                 # no tests at the entry
def pairs(t): return sub(r'\n +nl_apart\("phr_parse_pk", "[^"]*numbers", [^;]*;', '', t, 4)                   # as if places and numbers were one
def call(t): return sub(r'\n(int32_t nl_entry_pank_phr_parse_pk\()', r'\n__attribute__((noinline, noclone)) \1', t, 2)
def width(t): return sub(r'\(uintmax_t\)', '', t)
def tag(t): return sub(r'typedef struct \{ uint8_t tag; union', 'typedef struct { size_t tag; union', t, 2)
def trap(t): return sub(r'default: abort\(\);', 'default: __builtin_unreachable();', t)
def message(t):                                                                                        # give() gets the Message by its address
    t = sub(r'const nl_type_17 nl_local_21(?=, nl_type_15)', 'const nl_type_17 *const nl_local_21', t).replace('nl_local_21.f', 'nl_local_21->f')
    return sub(r'const nl_type_17 (nl_actual_15_1) = (nl_local_17);', r'const nl_type_17 *const \1 = &\2;', t)
def names(t):                                                                                          # no temporary that only renames another
    out = []
    for f in re.split(r'(?m)^(?=static |int32_t |_Bool )', t):
        const = set(re.findall(r'const (?:nl_\w+|size_t|uint8_t|_Bool|int32_t) (?:\*const )?(nl_\w+)', f)); m = {}; lines = []
        for l in f.split('\n'):
            k = re.fullmatch(r'\s*const (nl_\w+|size_t|uint8_t|_Bool|int32_t) (nl_\w+) = (nl_\w+);', l)
            if k and k[3] in const and all('carry' not in x and len(re.findall(rf'\b{x} = ', f)) <= 1 for x in (k[2], k[3])): m[k[2]] = m.get(k[3], k[3]); continue
            lines.append(re.sub(r'\bnl_\w+\b', lambda x: m.get(x[0], x[0]), l))
        out.append('\n'.join(lines))
    return ''.join(out)
V = collections.OrderedDict({'C1': [C1 / 'picohttpparser.c'], 'C1 again': [C1 / 'picohttpparser.c']})
def pank(name, t, *fs):
    for f in fs: t = f(t)
    d = W / f'v{len(V)}'; d.mkdir(); (d / 'pank.c').write_text(t); (d / 'pank.h').write_text(HEAD); (d / 'pank_extern.c').write_text(EXT)
    (d / 'lib.c').write_text(f'#include "{P}/entry_p2.c"\n#include "pank.c"\n#include "pank_extern.c"\n'); V[name] = [d / 'lib.c', f'-I{d}']
def hand(name, direct, *o):
    d = W / f'v{len(V)}'; d.mkdir()
    (d / 'lib.c').write_text('#include "hand.c"\n' + ('ssize_t phr_decode_chunked(struct phr_chunked_decoder *d, char *b, size_t *n) { return -1; }\n' if direct else (P / 'entry_p2.c').read_text().replace('#include "pank.h"', '')))
    V[name] = [d / 'lib.c', f'-I{H}', '-DTAG=uint8_t', *o, *(['-DDIRECT'] if direct else [])]
pank('P2', BASE)
for n, f in {'inline (the keyword)': keyword, 'inline (forced)': forced, 'no tests at the entry': tests, 'width of integers': width, 'width of tags': tag, 'temporaries': names, 'Message by address': message, 'no abort in switch': trap}.items(): pank('P2, ' + n, BASE, f)
pank('P2, no ten branches', NOBR)
pank('keyword, entry without the pairs of numbers', BASE, keyword, pairs); pank('keyword, no tests, entry a call', BASE, keyword, tests, call)
pank('keyword, no tests', BASE, keyword, tests); pank('keyword, no tests, no ten branches', NOBR, keyword, tests)
pank('all of them', NOBR, keyword, tests, width, tag, names, message, trap)
hand('hand', False); hand('hand, keyword', False, '-DINLINE=inline'); hand('hand, keyword, outputs written directly', True, '-DINLINE=inline')
F = ['-std=gnu17', '-w', f'-I{P}', f'-I{P}/upstream']
if WHAT == 'check':
    for v, a in V.items():
        q = []
        for cc, o in [(c, ['-O3']) for c in CC.values()] + [('gcc-14', ['-O1', '-fsanitize=address,undefined', '-fno-sanitize-recover'])]:
            d = ['-DPARSER_ONLY'] if v.startswith('hand') else []
            t = (P / 'compare.c').read_text()
            if d: t = t.replace('chunked(j, 0); chunked(j, 1); chunked(j, 1);', '')
            (W / 'compare.c').write_text(t); sh(cc, *F, *o, W / 'compare.c', P / 'original.c', *a, '-o', W / 'c'); q.append(sh(W / 'c').strip()); assert q[-1].startswith('agree')
        print(f'{v}: {len(q)} builds. {q[0]}', flush=True)   # clang calls rand() in another order, so its inputs differ
    sys.exit()
for cc in sys.argv[5:] or CC:
    best = collections.defaultdict(dict)
    for l, o in enumerate(LAYOUTS):
        for i, a in enumerate(V.values()): sh(CC[cc], *F, '-O3', *o.split(), H / 'speed.c', *a, '-o', W / f'x{i}')
        for _ in range(5):
            for i, v in enumerate(V):
                for r in sh(W / f'x{i}').splitlines(): k, x = r.split('\t'); best[v, k][l] = min(best[v, k].get(l, 1e9), float(x))
    ks = list(dict.fromkeys(k for _, k in best)); m = {k: statistics.median(x.values()) for k, x in best.items()}
    print(f'\n{cc} |', ' | '.join(ks), '\nC1, ns |', ' | '.join(f"{m['C1', k]:.1f}" for k in ks))
    for v in V: print(v, '|', ' | '.join(f"{m[v, k] / m['C1', k]:.2f} ({min(best[v, k].values()) / m['C1', k]:.2f}-{max(best[v, k].values()) / m['C1', k]:.2f})" for k in ks), flush=True)
