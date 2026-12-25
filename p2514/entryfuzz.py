"""python3 entryfuzz.py COMPILER SEED COUNT [CC FLAGS...]: random exported signatures and calls from C.

The answer of each call (which checks of section 31.1 it breaks, or the result
and every byte that it writes) is computed here, from the specification alone.
A call that breaks a promise that nobody can check is not made."""
import random, re, subprocess, sys, tempfile, os
A, SEED, COUNT = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
CC = sys.argv[4:] or ['gcc-14', '-O2']
W = {'u8': 1, 'i8': 1, 'm8': 1, 'byte': 1, 'bool': 1, 'u16': 2, 'i16': 2, 'm16': 2, 'u32': 4, 'i32': 4, 'm32': 4, 'u64': 8, 'i64': 8, 'm64': 8, 'usize': 8}
CT = {'usize': 'size_t', 'bool': 'bool', 'byte': 'uint8_t'}
ct = lambda v: CT.get(v) or (f'int{v[1:]}_t' if v[0] == 'i' else f'uint{v[1:]}_t')
FORMS = ['v', 'ov', 'ref', 'ref', 'arr', 'span', 'span', 'ospan', 'ospan', 'cstr', 'ocstr']
SIZE = 512
lit = lambda v, n: ('true' if n & 1 else 'false') if v == 'bool' else f'{v}({n})'

class P:
    def __init__(s, r, i, boolean):
        s.f = r.choice(FORMS); s.name = f'p{i}'
        s.v = 'u8' if 'cstr' in s.f else r.choice([v for v in W if boolean or v != 'bool'])
        s.w = s.f in ('ref', 'arr', 'span', 'ospan') and r.random() < .5
        s.n = r.randint(1, 5); s.nonnull = s.f in ('ref', 'arr', 'span', 'cstr'); s.const = r.randint(1, 100)
        if s.v == 'byte':  # no literal
            s.f = r.choice(['v', 'ref', 'arr']); s.w = False; s.nonnull = s.f != 'v'
        m = 'write' if s.w else 'read'
        s.type = {'v': s.v, 'ov': f'Option<{s.v}>', 'ref': f'ref<{m},{s.v}>', 'arr': f'ref<{m},Array<{s.v},{s.n}>>',
                  'span': f'span<{m},{s.v}>', 'cstr': 'span<read,u8>', 'ospan': f'Option<span<{m},{s.v}>>', 'ocstr': 'Option<span<read,u8>>'}[s.f]
        s.decl = ('nonnull ' if s.nonnull else '') + ('cstr ' if 'cstr' in s.f else '') + f'{s.name}: {s.type}'
        s.counted = s.f in ('span', 'ospan'); s.isspan = s.f in ('span', 'ospan', 'cstr', 'ocstr')
    def on_span(s, body, none):  # body uses SPAN
        if s.f in ('span', 'cstr'): return body.replace('SPAN', s.name)
        return f'match {s.name} {{ None => {{ {none} }}, Some(got_{s.name}) => {{ {body.replace("SPAN", "got_" + s.name)} }}, }}'
    def pick(s, k):
        d = lit(s.v, s.const)
        if s.f == 'v': return s.name
        if s.f == 'ov': return f'match {s.name} {{ None => {{ {d} }}, Some(got_{s.name}) => {{ got_{s.name} }}, }}'
        if s.f == 'ref': return f'read({s.name})'
        if s.f == 'arr': return f'read(element(array_span({s.name}), usize({k % s.n})))'
        return s.on_span(f'if (usize({k}) < len(SPAN)) {{ read(element(SPAN, usize({k}))) }} else {{ {d} }}', d)
    def put(s, k):
        d = lit(s.v, s.const)
        if s.f == 'ref': return f'store({s.name}, {d});'
        if s.f == 'arr': return f'store(element(array_span({s.name}), usize({k % s.n})), {d});'
        return s.on_span(f'if (usize({k}) < len(SPAN)) {{ store(element(SPAN, usize({k})), {d}); unit }} else {{ unit }}', 'unit') + ';'

class F:
    def __init__(s, r, i):
        s.name = f'f{i}'; s.boolean = r.random() < .3
        s.ps = [P(r, k, s.boolean) for k in range(r.randint(1, 5))]
        s.j = r.randrange(len(s.ps)); s.k = r.randint(0, 3); s.kw = [r.randint(0, 3) for _ in s.ps]
        s.length = s.ps[s.j].isspan and r.random() < .3
        p = s.ps[s.j]; s.res = 'usize' if s.length else p.v
        s.first = r.random() < .5
        value = p.on_span('len(SPAN)', 'usize(77)') if s.length else p.pick(s.k)
        puts = ' '.join(q.put(k) for q, k in zip(s.ps, s.kw) if q.w)
        s.text = f'export(c) fn {s.name}({", ".join(q.decl for q in s.ps)}) -> {s.res} {{\n    ' + (f'let r = {value}; {puts} r' if s.first else f'{puts} {value}') + '\n}\n'

def memory(f): return bytes([(i * 37 + 11 >> 3) & 1 if f.boolean else (0 if i % 29 == 28 else (i * 37 + 11) & 255) for i in range(SIZE - 1)] + [0])
ARENA = 1 << 46  # stands for any address of the arena; the constants stay far from it
def call(r, f):
    """arguments in C, the broken checks, (result, writes)"""
    mem = memory(f); args, rng, bad, at, vals = [], [], set(), [], []
    near = r.randrange(0, 256)
    for p in f.ps:
        w = W[p.v]
        if p.f == 'v':
            x = r.choice([0, 1, 200, 2**(8 * w) - 1, r.getrandbits(8 * w)]) % 2**(8 * w); x = x & 1 if p.v == 'bool' else x
            args.append(f'({ct(p.v)}){x}ull'); vals.append(x); at.append(None); rng.append(None); continue
        kind = r.random(); n = {'ref': 1, 'ov': 1, 'arr': p.n}.get(p.f, r.choice([0, 0, 1, 2, 3, 5]))
        if kind < .1: a = None
        elif kind < .16 and 'cstr' not in p.f: a = 2**64 - r.choice([1, 2, 4, 8, 16, 24])
        elif kind < .2 and 'cstr' not in p.f: a = r.choice([1, 2, 8])
        elif kind < .7: a = ARENA + max(0, near + r.randint(-12, 12))
        else: a = ARENA + r.randrange(0, SIZE - 64)
        if a and a < 2**63 and r.random() < .85: a -= a % w; a = a or w
        if p.counted and r.random() < .08: n = r.choice([2**64 - 1, 2**63, (2**63 - 1) // w, (2**63 - 1) // w + 1, 2**64 // w + 1 if w > 1 else 2**62])
        if a is None and p.counted and r.random() < .5: n = r.choice([0, 9, 2**64 - 1])
        args.append('NULL' if a is None else f'(void *)(arena + {a - ARENA})' if ARENA <= a < ARENA + SIZE else f'(void *)(uintptr_t){a}ull')
        if p.counted: args.append(f'{n}ull')
        if 'cstr' in p.f and a is not None: n = mem.index(0, a - ARENA) - (a - ARENA)
        at.append(a); vals.append(n)
        if a is None:
            if p.nonnull: bad.add(1)
            rng.append(None); continue
        if n * w > 2**63 - 1: bad.add(2)
        if a + n * w > 2**64 - 1: bad.add(3)
        if n and a % w: bad.add(5)
        rng.append((a, a + n * w) if n else None)
    for i, p in enumerate(f.ps):
        for j, q in enumerate(f.ps[:i]):
            x, y = rng[i], rng[j]
            if x and y and (p.w or q.w) and 'ov' not in (p.f, q.f) and not (p.isspan and q.isspan and p.v == q.v) and x[0] < y[1] and y[0] < x[1]: bad.add(4)
    if bad: return args, bad, None
    if any(x and not (ARENA <= x[0] and x[1] <= ARENA + SIZE) for x in rng): return None
    m = bytearray(mem)
    early = {i: int.from_bytes(m[a - ARENA:a - ARENA + W[p.v]], 'little') for i, (p, a) in enumerate(zip(f.ps, at)) if p.f == 'ov' and a is not None}
    def pick():
        p, a, n = f.ps[f.j], at[f.j], vals[f.j]; w = W[p.v]; d = p.const & 1 if p.v == 'bool' else p.const
        if p.f == 'v': return n
        if f.length: return 77 if a is None else n
        if a is None: return d
        if p.f == 'ov': return early[f.j]
        k = 0 if p.f == 'ref' else f.k % p.n if p.f == 'arr' else f.k
        return int.from_bytes(m[a - ARENA + k * w:][:w], 'little') if k < n else d
    def puts():
        for p, a, n, k in zip(f.ps, at, vals, f.kw):
            if not p.w or a is None: continue
            w = W[p.v]; k = 0 if p.f == 'ref' else k % p.n if p.f == 'arr' else k; d = p.const & 1 if p.v == 'bool' else p.const
            if k < n: m[a - ARENA + k * w:a - ARENA + k * w + w] = d.to_bytes(w, 'little')
    if f.first: x = pick(); puts()
    else: puts(); x = pick()
    return args, bad, (x, [(i, b) for i, b in enumerate(m) if b != mem[i]])

HEAD = '''#include "x.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>
static _Alignas(64) unsigned char arena[%d], want[%d];
static void fill(int boolean) { for (int i = 0; i < %d; ++i) arena[i] = (unsigned char)(boolean ? (i * 37 + 11) >> 3 & 1 : i %% 29 == 28 ? 0 : i * 37 + 11); arena[%d] = 0; memcpy(want, arena, sizeof arena); }
#define CASE(k, code) do { int fd[2]; if (pipe(fd)) return 9; fflush(stdout); pid_t p = fork(); if (!p) { dup2(fd[1], 2); close(fd[0]); code _exit(memcmp(arena, want, sizeof arena) ? 7 : 0); } \\
  close(fd[1]); char b[4096]; size_t n = 0; ssize_t g; while ((g = read(fd[0], b + n, sizeof b - 1 - n)) > 0) n += (size_t)g; b[n] = 0; close(fd[0]); int s; waitpid(p, &s, 0); \\
  char *e = strchr(b, 10); if (e && !strstr(b, "Sanitizer")) *e = 0; printf("%%d %%d %%d %%s\\n", k, WIFEXITED(s) ? WEXITSTATUS(s) : -1, WIFSIGNALED(s) ? WTERMSIG(s) : 0, b); } while (0)
int main(void) {
''' % (SIZE, SIZE, SIZE, SIZE - 1)
r = random.Random(SEED); tally = {}; wrong = 0; functions = calls = 0
with tempfile.TemporaryDirectory() as d:
    os.chdir(d)
    while functions < COUNT:
        fs = [F(r, i) for i in range(r.randint(1, 8))]; functions += len(fs)
        open('x.nl', 'w').write(''.join(f.text for f in fs))
        q = subprocess.run([A, '--emit-c-library', 'x', 'x.nl'], capture_output=True, text=True)
        if q.returncode:
            wrong += 1; print('REFUSED', q.stderr, open('x.nl').read()); continue
        cases, body = [], []
        for f in fs:
            for _ in range(60):
                c = call(r, f)
                if not c: continue
                args, bad, good = c; k = len(cases); cases.append((f, args, bad, good))
                if good: code = f'fill({int(f.boolean)}); ' + ' '.join(f'want[{i}] = {b};' for i, b in good[1]) + f' {{ {ct(f.res)} got = {f.name}({", ".join(args)}); if (memcmp(&got, &(uint64_t){{{good[0]}ull}}, sizeof got)) _exit(6); }}'
                else: code = f'fill({int(f.boolean)}); (void){f.name}({", ".join(args)});'
                body.append(f'CASE({k}, {code});\n')
        open('m.c', 'w').write(HEAD + ''.join(body) + 'return 0; }\n')
        g = subprocess.run([*CC, '-std=gnu17', '-Wall', '-Wextra', '-Werror', '-c', 'x.c', '-o', 'x.o'], capture_output=True, text=True)
        g2 = g.returncode or subprocess.run([*CC, '-std=gnu17', '-w', 'm.c', 'x.o', '-o', 'm'], capture_output=True, text=True).returncode
        if g2: wrong += 1; print('C', g.stderr[:900], open('x.nl').read()); continue
        out = subprocess.run(['./m'], capture_output=True, text=True, errors='replace').stdout.splitlines()
        calls += len(cases); seen = 0
        for line in out:
            m = re.match(r'(\d+) (-?\d+) (\d+) ?(.*)', line)
            if not m: continue
            f, args, bad, good = cases[int(m[1])]; seen += 1
            said = re.match(rf'NewLang: {f.name}: (p\d(?: and p\d)?): (\d): ', m[4])
            ok = (m[3] == '6' and said and int(said[2]) in bad) if bad else (m[2] == '0' and not m[4])
            tally[(tuple(sorted(bad)), said[2] if said else m[2])] = tally.get((tuple(sorted(bad)), said[2] if said else m[2]), 0) + 1
            if not ok: wrong += 1; print('WRONG', line, sorted(bad), good, args, f.text) if wrong < 6 else 0
        if seen != len(cases): wrong += 1; print('LOST', seen, len(cases))
print(functions, 'functions', calls, 'calls', wrong, 'wrong')
one = lambda b: sum(n for (x, _), n in tally.items() if x == b)
print('right', one(()), 'breaking only', {k: one((k,)) for k in range(1, 6)}, 'several', sum(n for (x, _), n in tally.items() if len(x) > 1))
