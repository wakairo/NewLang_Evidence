"""handmade.py: an entry written by hand in C for a signature of model.py, right or with one fault on purpose. It checks the calls and the driver before any compiler has the feature, and shows which faults the calls find."""
from model import CTYPE, SIZE, SPAN, CSTR, NONNULL, WRITE, cparams
FAULTS = {
    'no check 1': '', 'no check 2': '', 'no check 3': '', 'no check 4': '', 'no check 5': '',
    'checks 2 and 3 multiply in size_t': '', 'check 3 allows a range that ends at 2^64': '', 'check 4 looks at the first address only': '', 'check 4 compares writes only': '',
    'check 4 counts ranges that touch': '', 'check 4 counts empty ranges': '', 'check 4 also for spans of one type': '', 'check 4 exempts a span and a ref of one type': '', 'check 4 exempts all spans': '', 'check 4 also for two reads': '',
    'check 4 leaves out cstr': '', 'check 4 also for Option<V>': '', 'check 5 also for empty ranges': '', 'check 5 leaves out ref': '', 'checks 2, 3 and 5 leave out Option<V>': '',
    'NULL is allowed when the count is 0': '', 'Option: NULL with a count stops': '', 'Option: NULL with a count is a Some': '', 'Option: a count of 0 is None': '', 'cstr is measured before NULL is asked': '', 'cstr counts the last 0': '', 'the count is in bytes': '',
    'Option<V> is read late': '', 'the body starts before the checks': '', 'the diagnostic has no number': '', 'the diagnostic names no argument': ''}


def library(fn, params, fault=None):
    f = lambda x: fault == x
    assert fault is None or fault in FAULTS
    proto = f'size_t {fn}(' + ', '.join(c + ('' if c.endswith('*') else ' ') + n for n, c in cparams(params)) + ')'
    o = ['#include "lib.h"', '#include <stdio.h>', '#include <stdlib.h>', '#include <string.h>',
         '_Noreturn static void stop(const char *a, int n) { fprintf(stderr, "' + fn + ': %s: %s\\n", ' + ('""' if f('the diagnostic names no argument') else 'a') + ', ' + ('""' if f('the diagnostic has no number') else '(const char *[]){"", "check 1", "check 2", "check 3", "check 4", "check 5"}[n]') + '); abort(); }', proto + ' {']
    P = [(n, p) for n, p in params if p[0] != 'val']
    check, pre = [], []
    for n, (kind, t, N) in P:
        size, pt = SIZE[t], f'(uintptr_t){n}'
        count = f'{n}_len' if kind in SPAN else f'c_{n}' if kind in CSTR else f'(size_t){N}' if kind in ('ar', 'aw') else '(size_t)1'
        if kind in CSTR:
            pre.append(f'size_t c_{n} = ' + ('' if f('cstr is measured before NULL is asked') else f'!{n} ? 0 : ') + f'strlen({n})' + (' + 1;' if f('cstr counts the last 0') else ';'))
        if kind in NONNULL and not f('no check 1'):
            check.append(f'if (!{n}' + (f' && {count}' if kind in SPAN and f('NULL is allowed when the count is 0') else '') + f') stop("{n}", 1);')
        if kind in ('os', 'ow') and f('Option: NULL with a count stops'):
            check.append(f'if (!{n} && {count}) stop("{n}", 1);')
        skip = kind == 'opt' and f('checks 2, 3 and 5 leave out Option<V>')
        if kind not in CSTR and not skip:
            if not f('no check 2'):
                check.append(f'if ({n} && ' + (f'{count} * {size} > (size_t)PTRDIFF_MAX' if f('checks 2 and 3 multiply in size_t') else f'{count} > (size_t)PTRDIFF_MAX / {size}') + f') stop("{n}", 2);')
            if f('checks 2 and 3 multiply in size_t'):
                check.append(f'if ({n} && {pt} + {count} * {size} < {pt}) stop("{n}", 3);')
            elif not f('no check 3'):
                top = f'(UINTPTR_MAX - {pt})' + (f' / {size} + 1' if f('check 3 allows a range that ends at 2^64') else f' / {size}')
                check.append(f'if ({n} && {count} > {top}) stop("{n}", 3);')
            if not f('no check 5') and not (kind in ('rr', 'rw', 'ar', 'aw') and f('check 5 leaves out ref')):
                check.append(f'if ({n} && ' + ('' if f('check 5 also for empty ranges') else f'{count} && ') + f'{pt} % {size}) stop("{n}", 5);')
        check.append(f'uintptr_t b_{n} = {pt}, z_{n} = {n} ? {pt} + {count} * {size} : 0; (void)b_{n}; (void)z_{n};')
    for i, (n, (kind, t, _)) in enumerate(P):
        for m, (kind2, t2, _) in P[:i]:
            opt = 'opt' in (kind, kind2)
            if f('no check 4') or opt and not f('check 4 also for Option<V>') or f('check 4 leaves out cstr') and {kind, kind2} & CSTR:
                continue
            w = (kind in WRITE) + (kind2 in WRITE)
            if w < (2 if f('check 4 compares writes only') else 0 if f('check 4 also for two reads') else 1):
                continue
            s, s2 = kind in SPAN | CSTR, kind2 in SPAN | CSTR
            exempt = s and s2 and t == t2 and not f('check 4 also for spans of one type') or (s or s2) and t == t2 and f('check 4 exempts a span and a ref of one type') or s and s2 and f('check 4 exempts all spans')
            if exempt:
                continue
            lt = '<=' if f('check 4 counts ranges that touch') else '<'
            some = f'{n} && {m} && ' + ('' if f('check 4 counts empty ranges') else f'b_{n} < z_{n} && b_{m} < z_{m} && ')
            check.append(f'if ({some}' + (f'b_{n} == b_{m}' if f('check 4 looks at the first address only') else f'b_{n} {lt} z_{m} && b_{m} {lt} z_{n}') + f') stop("{m}/{n}", 4);')
    read, body = [], []
    for k, (n, (kind, t, N)) in enumerate(P):
        size, ct, w = SIZE[t], CTYPE[t], kind in WRITE
        eq = lambda x: '1' if t == 'byte' else f'({x}) ? 1 : 2' if t == 'bool' else f'({x}) == e_{n} ? 1 : 2'
        c = f'{n}_len' + (f' / {size}' if f('the count is in bytes') else '') if kind in SPAN else f'c_{n}' if kind in CSTR else str(N) if kind in ('ar', 'aw') else '1'
        at = 'at' if kind in SPAN | CSTR | {'ar', 'aw'} else '0'
        none = '0' if kind in ('os', 'ow') and f('Option: NULL with a count is a Some') else f'!{n}'
        if kind in ('os', 'ow') and f('Option: a count of 0 is None'):
            none += f' || !{n}_len'
        x = f'((const {"uint8_t" if kind in CSTR else ct} *){n})[{at}]'
        if kind == 'opt' and not f('Option<V> is read late'):
            read.append(f'{ct} v_{n} = {n} ? *{n} : 0;')
            x = f'v_{n}'
        body.append(f'size_t r{k}; if ({none}) r{k} = 77; else if ({at} < {c}) {{ ' + (f'{n}[{at}] = e_{n}; ' if w else '') + f'r{k} = sel == {2 * k} ? {c} : {eq(x)}; }} else r{k} = sel == {2 * k} ? {c} : 3;')
    last = '99'
    for j in reversed(range(len(P))):
        last = f'sel < {2 * j + 2} ? r{j} : {last}'
    if f('the body starts before the checks'):
        check = [f'if ({n} && {n}{"_len > 0 && " + n + "_len < 4096" if k in SPAN else ""} && (uintptr_t){n} >> 44 == 2 && (uintptr_t){n} % {SIZE[t]} == 0) {n}[0] ^= 1, {n}[0] = {n}[0];' for n, (k, t, _) in P if k in WRITE][:1] + check
    o += ['    ' + x for x in pre + check + read + body] + [f'    return {last};', '}']
    return '#include <stddef.h>\n#include <stdint.h>\n#include <stdbool.h>\n' + proto + ';\n', '\n'.join(o) + '\n'
