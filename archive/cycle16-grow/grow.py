#!/usr/bin/env python3
"""grow.py NEWLANGC [LENGTH]: the fixed example "add to a growing array in a loop" (#2558, 2), in every form, always the same files.

For each form: what CHECK says, whether it becomes C, the exact sums for 14 lengths, every allocation failing in turn (ASan, UBSan, LSan), and with LENGTH the time beside ref.c in ms (-O3, GCC 14 and Clang).
one-push.nl adds one number only, so it is checked and not run."""
import os
import re
import subprocess
import sys
import tempfile
D = os.path.dirname(os.path.abspath(__file__))
FORMS = (('one-push', '1回だけ追加する（関数へ抽出）', '中（追加のA群）'), ('stages', '段を19並べる（最長 524,288）', '中'), ('count-first', '先に数えて1回だけ確保する', '中'),
         ('recursion', '再帰で持ち主を渡す', '中（§13.5c。ただし精度で断ってよい、とある）'), ('nested-loop', '入れ子のくり返し', '持ち主を回す所が外（§3.2c）'),
         ('owner-in-loop-variable', 'くり返しの変数で持ち主を回す', '外（§3.2c、Deferred）'), ('owner-exchanged-in-field', '欄の中の持ち主を取り替える', '外（§3.2c、Deferred）'))


def run(*a, **k): return subprocess.run(a, capture_output=True, text=True, **k)


def body(f): return sum(1 for l in open(f) if l.strip() and not l.strip().startswith('//'))


def main():
    print('| 形 | 仕様 | 行 | 結果 |' + (' 時間 GCC 14 | 時間 Clang |' if len(sys.argv) > 2 else '') + '\n| --- | --- | ---: | --- |' + (' ---: | ---: |' if len(sys.argv) > 2 else ''))
    with tempfile.TemporaryDirectory() as d:
        def time(files, cc):
            q = run(cc, '-std=gnu17', '-O3', *files, D + '/use.c', D + '/oom.c', '-Wl,--wrap=malloc,--wrap=calloc', '-I' + d, '-o', d + '/t')
            return run(d + '/t', sys.argv[2]).stdout.strip() if not q.returncode else 'C does not compile'
        T = [time([D + '/ref.c'], c) for c in ('gcc-14', 'clang')] if len(sys.argv) > 2 else []
        print(f'| Cの普通の書き方 | | {body(D + "/ref.c")} | 正しい |' + ''.join(f' {t} |' for t in T))
        for n, name, spec in FORMS:
            q = run(sys.argv[1], '--check', f'{D}/{n}.nl')
            cells = ''
            if q.returncode: r = '断る ' + re.search(r'\[([A-Z0-9-]+)\]', q.stderr)[1]
            else:
                q = run(sys.argv[1], '--emit-c-library', f'{d}/{n}', f'{D}/{n}.nl')
                if q.returncode: r = 'CHECKは通り、Cにならない'
                elif n == 'one-push': r = '受理し、Cになる'
                else:
                    q = run('gcc-14', '-std=gnu17', '-O1', '-g', '-fsanitize=address,undefined', '-fno-sanitize-recover=all', '-I' + d, f'{d}/{n}.c', D + '/use.c', D + '/oom.c', '-Wl,--wrap=malloc,--wrap=calloc', '-o', d + '/a')
                    q = run(d + '/a') if not q.returncode else q
                    r = q.stdout.strip() if not q.returncode else 'WRONG ' + (q.stdout + q.stderr)[:200]
                    if T: cells = ''.join(f' {time([f"{d}/{n}.c"], c)} |' for c in ('gcc-14', 'clang'))
            print(f'| {name} | {spec} | {body(f"{D}/{n}.nl")} | {r} |' + (cells or (' | |' if T else '')))


main()
