#!/usr/bin/env python3
"""axes.py NEWLANGC: programs that grow along one axis at a time, and the work that CHECK does for each (#2534).
NEWLANGC is built from a tree changed by instrument.py. `main` is empty, so each function is checked once."""
import json, os, resource, subprocess, sys, tempfile
C = sys.argv[1]; END = 'fn main() -> unit { unit }\n'

def facts(k):
    return ''.join(f', f{i}: usize, g{i}: usize' for i in range(k)), \
           ''.join(f' if (f{i} <= g{i}) {{ unit }} else {{ return usize(0); }};\n' for i in range(k))

def arms(k, n, wrong=False):
    """n choices one after the other between two indices below the length, k unrelated conditions before them"""
    P, G = facts(k); o = f'fn f(t: span<read, u8>, a: usize, b: usize, c: bool{P}) -> usize {{\n{G}'
    o += ' if (a <= len(t)) { unit } else { return usize(0); };\n if (b <= len(t)) { unit } else { return usize(0); };\n'
    last = 'b'
    for i in range(n):
        o += f' let x{i} = if (c) {{ a }} else {{ {last} }};\n'; last = f'x{i}'
    return o + f' {"len(t) - b - " + last if wrong else "len(t) - " + last}\n}}\n'.replace('len(t) - b - ', 'let z = len(t) - b; z - ') + END

def deep(k, n):
    """a choice inside an arm of a choice, n deep"""
    P, G = facts(k); o = f'fn f(t: span<read, u8>, a: usize, b: usize, q: usize{P}) -> usize {{\n{G}'
    o += ' if (a <= len(t)) { unit } else { return usize(0); };\n if (b <= len(t)) { unit } else { return usize(0); };\n'
    x = 'b'
    for i in range(n): x = f'if (q == usize({i})) {{ a }} else {{ {x} }}'
    return o + f' let x = {x};\n len(t) - x\n}}\n' + END

def loop(k, states, wrong=False):
    """states change places on every turn; k unrelated conditions"""
    P, G = facts(k); S = [f's{i}' for i in range(states)]
    o = 'fn f(t: span<read, u8>' + ''.join(f', {s}0: usize' for s in S) + f'{P}) -> usize {{\n{G}'
    for s in S[:len(S) - wrong]: o += f' if ({s}0 <= len(t)) {{ unit }} else {{ return usize(0); }};\n'
    o += ' let r = loop (i = usize(0), ' + ', '.join(f'{s} = {s}0' for s in S) + ') {\n  if (i < len(t)) { continue(i + usize(1), ' + ', '.join(S[1:] + S[:1]) + '); } else { break s0; }\n };\n'
    return o + ' len(t) - r\n}\n' + END

def owners(n, paths):
    """n heap arrays, one inside the Some arm of the other; every failure releases those before it. Then choices"""
    o = 'fn f(n: usize, c: bool) -> usize {\n'; close = ''
    for i in range(n):
        o += f' match try_heap_array<u8>(n) {{ None => {{ {" ".join(f"release_heap(h{j});" for j in range(i))} usize({i}) }}, Some(v{i}) => {{ let h{i} = v{i};\n'; close = ' }, }' + close
    for p in range(paths): o += f' let y{p} = if (c) {{ usize({p}) }} else {{ usize({p + 1}) }};\n'
    return o + ' '.join(f'release_heap(h{j});' for j in range(n)) + ' usize(9)' + close + '\n}\n' + END

def returns(n, paths):
    """n heap arrays held while the function can return early at `paths` places"""
    o = 'fn f(n: usize, q: usize) -> usize {\n'; close = ''; free = ' '.join(f'release_heap(h{j});' for j in range(n))
    for i in range(n):
        o += f' match try_heap_array<u8>(n) {{ None => {{ {" ".join(f"release_heap(h{j});" for j in range(i))} usize({i}) }}, Some(v{i}) => {{ let h{i} = v{i};\n'; close = ' }, }' + close
    for p in range(paths): o += f' if (q == usize({p})) {{ {free} return usize({p}); }} else {{ unit }};\n'
    return o + free + ' usize(9)' + close + '\n}\n' + END

def calls(depth, width):
    """each function calls the one before it `width` times"""
    o = 'fn f0(a: usize) -> usize { a / usize(2) }\n'
    for d in range(1, depth + 1):
        o += f'fn f{d}(a: usize) -> usize {{\n' + ''.join(f' let x{w} = f{d - 1}({"a" if not w else f"x{w - 1}"});\n' for w in range(width)) + f' x{width - 1}\n}}\n'
    return o + END

HALF = 'fn half(n: usize, c: bool) -> usize {\n let x = if (c) { n / usize(2) } else { n / usize(4) };\n let z = n - x;\n z\n}\n'

def callers(n, asserts=True, before=''):
    """main calls one small function n times. Each result comes from a choice, and an assert speaks of it"""
    return HALF + before + 'fn main() -> unit {\n' + ''.join(
        f' let v{i} = half(usize({8 * i + 8}), {"true" if i % 2 else "false"});\n' + (f' assert(v{i} >= usize(1));\n' if asserts else '') for i in range(n)) + ' unit\n}\n'

def shared(n, wrong=False):
    """n unrelated values from choices, each with a condition, before one question"""
    o = f'fn f(a: usize, b: usize, c: bool) -> usize {{\n'
    for i in range(n): o += f' let x{i} = if (c) {{ a / usize({i + 2}) }} else {{ b / usize({i + 2}) }};\n if (x{i} <= usize({100 + i})) {{ unit }} else {{ return usize(0); }};\n'
    return o + (' b - a\n}\n' if wrong else ' if (a <= b) { b - a } else { usize(1) }\n}\n') + END

def sealed(n, others):
    """main calls a function with a loop n times, beside `others` functions that nothing calls"""
    o = 'fn f(t: usize) -> usize {\n loop (i = usize(0)) {\n  if (i < t) { continue(i + usize(1)); } else { break i; }\n }\n}\n'
    for k in range(others): o += f'fn g{k}(a: usize, b: usize) -> usize {{\n if (a <= b) {{ b - a }} else {{ if (a <= usize({k})) {{ a / usize(2) }} else {{ a % usize({k + 1}) }} }}\n}}\n'
    return o + 'fn main() -> unit {\n' + ''.join(f' let v{i} = f(usize({i}));\n' for i in range(n)) + ' unit\n}\n'

def run(source):
    out = tempfile.mktemp(); a = resource.getrusage(resource.RUSAGE_CHILDREN)
    q = subprocess.run([C, '--check', '/dev/stdin'], input=source, capture_output=True, text=True, env=dict(os.environ, NLM='2', NLM_OUT=out))
    b = resource.getrusage(resource.RUSAGE_CHILDREN); d = json.loads(open(out).read()); os.remove(out)
    s = sum(d['states']); T = d['total']; k = d['ticks']
    return (f'{b.ru_utime - a.ru_utime:.2f} | {"accepted" if q.returncode == 0 else q.stderr.split("[")[-1].split("]")[0]} | {s:,} | {100 * sum(d["again_states"]) // max(1, s)}% | {sum(d["limit"])} | '
            f'{d["inquiries"]:,} | {d["joins"]:,} | {d["questions"]:,} | {d["passes"]} | {d["bodies"]:,} | {d["clones"]:,} | {d["clone_bytes"] / 1e6:.1f} | {d["seal_bytes"] / 1e6:.1f} | '
            f'{100 * sum(k) // T}/{100 * d["clone_ticks"] // T}/{100 * d["seal_ticks"] // T}')

AXES = [('calls of one function in main, with asserts', callers, (1, 2, 4, 8, 16, 32)),
        ('calls of one function in main, no asserts', lambda n: callers(n, False), (1, 2, 4, 8, 16, 32)),
        ('unrelated values from choices, accepted', shared, (0, 1, 2, 4, 8, 12, 16)),
        ('unrelated values from choices, refused', lambda n: shared(n, True), (0, 1, 2, 4, 8, 12, 16)),
        ('8 calls of a loop, functions that nothing calls', lambda n: sealed(8, n), (0, 10, 20, 40, 80)),
        ('20 other functions, calls of a loop', lambda n: sealed(n, 20), (1, 4, 8, 16, 32)),
        ('choices one after the other', lambda n: arms(2, n), (1, 2, 4, 8)),
        ('choices inside each other', lambda n: deep(2, n), (1, 2, 4, 8, 12)),
        ('loop, unrelated conditions, 2 states, accepted', lambda n: loop(n, 2), (0, 4, 8, 16, 24)),
        ('loop, unrelated conditions, 2 states, refused', lambda n: loop(n, 2, True), (0, 4, 8, 16, 24)),
        ('loop, states, accepted', lambda n: loop(0, n), (1, 2, 4, 6)),
        ('loop, states, refused', lambda n: loop(0, n, True), (1, 2, 4, 6)),
        ('heap arrays, 8 choices', lambda n: owners(n, 8), (1, 2, 4, 8)),
        ('4 heap arrays, choices', lambda n: owners(4, n), (0, 4, 8, 16)),
        ('4 heap arrays, early returns', lambda n: returns(4, n), (0, 4, 8, 16)),
        ('call depth, 2 calls each', lambda n: calls(n, 2), (2, 4, 6, 8, 10)),
        ('calls one after the other', lambda n: calls(1, n), (4, 16, 64, 128))]
if __name__ == '__main__':
    print('| axis | size | s | verdict | states | repeated | at the limit | inquiries | joins | questions | loop passes | bodies | clones | cloned MB | sealed MB | share % search/clone/seal |\n' + '| --- ' * 16 + '|')
    for name, make, sizes in AXES:
        for n in sizes: print(f'| {name} | {n} | {run(make(n))} |', flush=True)
