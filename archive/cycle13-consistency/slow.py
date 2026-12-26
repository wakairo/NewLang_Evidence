#!/usr/bin/env python3
"""slow.py NEWLANGC [NEWLANGC ...]: right loops that grow along one axis at a time; the user time of CHECK (#2528).

Every state starts below its own limit, and every limit is below the length. The states change places on every turn, so what holds for one of them at
the start holds for none of them later: only the length bounds them all. `facts` are relations of other parameters, which help nothing."""
import resource
import subprocess
import sys


def prog(states=2, ifs=0, facts=0, loops=1, turn=True, wrong=False):
    S = [f's{i}' for i in range(states)]
    P = ', '.join(f'{s}0: usize, {s}n: usize' for s in S) + ''.join(f', f{i}: usize, g{i}: usize' for i in range(facts))
    o = f'fn f(t: span<read, u8>, {P}) -> usize {{\n'
    for a, b in [x for s in S for x in ((s + '0', s + 'n'), (s + 'n', 'len(t)'))] + [(f'f{i}', f'g{i}') for i in range(facts)]:
        if not (wrong and b == 'len(t)' and a == S[-1] + 'n'):
            o += f' if ({a} <= {b}) {{ unit }} else {{ return usize(0); }};\n'
    for k in range(loops):
        start = [s + '0' for s in S] if k == 0 else [f'r{k - 1}'] + [s + '0' for s in S[1:]]
        o += f' let r{k} = loop (i = usize(0), ' + ', '.join(f'{s} = {x}' for s, x in zip(S, start)) + ') {\n  if (i < len(t)) {\n'
        for j in range(ifs):
            o += f'   if (read(element(t, i)) == u8({j})) {{ continue(i + usize(1), ' + ', '.join(S if turn and j % 2 else S[1:] + S[:1]) + '); } else { unit };\n'
        o += '   continue(i + usize(1), ' + ', '.join(S[1:] + S[:1] if turn else S) + ');\n  } else { break s0; }\n };\n'
        o += f' let w{k} = subspan(t, usize(0), r{k});\n'
    return o + f' len(t) - r{loops - 1}\n}}\nfn main() -> unit {{ unit }}\n'


def time(c, s):
    a = resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime
    try:
        q = subprocess.run([c, '--check', '/dev/stdin'], input=s, capture_output=True, text=True, timeout=60)
    except subprocess.TimeoutExpired:
        return 'over 60 s'
    return f'{resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime - a:.2f} ' + ('accepted' if q.returncode == 0 else q.stderr.split('[')[-1].split(']')[0])


if __name__ == '__main__':
    print('| axis | size | ' + ' | '.join(sys.argv[1:]) + ' |\n' + '| --- | --- |' + ' --- |' * len(sys.argv[1:]))
    for k, V in (('states', (1, 2, 3, 4, 6, 8)), ('ifs', (1, 2, 4, 6, 8, 12)), ('facts', (2, 4, 8, 12, 16)), ('loops', (2, 3, 4, 6)),
                 ('states, ifs', ((3, 3), (4, 4), (4, 8))), ('states, facts', ((3, 8), (4, 8))), ('states, wrong', ((2, True), (3, True), (4, True), (6, True)))):
        for v in V:
            s = prog(**dict(zip(k.split(', '), v if isinstance(v, tuple) else (v,))))
            print(f'| {k} | {v} | ' + ' | '.join(time(c, s) for c in sys.argv[1:]) + ' |', flush=True)
