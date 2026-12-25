"""model.py: what a call from C must do, from the text of the entry (#2491, Evidence aa25f74d, section 31.1). No compiler and no C is used.

A parameter is (kind, type, N). Kinds: val, opt (Option<V>), rr/rw (nonnull ref), ar/aw (nonnull ref to Array<V,N>), os/ow (Option<span>), ns/nw (nonnull span), oc/nc (cstr).
A call gives one integer for each C parameter: a value, an address, or an address and a count."""
SIZE = dict(i8=1, i16=2, i32=4, i64=8, u8=1, u16=2, u32=4, u64=8, m8=1, m16=2, m32=4, m64=8, usize=8, bool=1, byte=1)
CTYPE = {**{f'{a}{b}': f'{c}int{b}_t' for a, c in (('i', ''), ('u', 'u'), ('m', 'u')) for b in (8, 16, 32, 64)}, 'usize': 'size_t', 'bool': 'bool', 'byte': 'uint8_t'}
BASE, BYTES = 0x200000000000, 8192  # the memory of the calls; the pages before and after it cannot be touched
PTRDIFF_MAX, TOP = 2**63 - 1, 2**64 - 1
SPAN, CSTR, NONNULL, WRITE = {'os', 'ow', 'ns', 'nw'}, {'oc', 'nc'}, {'rr', 'rw', 'ar', 'aw', 'ns', 'nw', 'nc'}, {'rw', 'aw', 'ow', 'nw'}


def start(j, strings):
    """The bytes before call j: 0 or 1, so that they are a value of every type. A string is 1 1 1 ... 0."""
    m = bytearray(((k * 2654435761 % 2**32 >> 13) ^ (j * k >> 4) ^ j) & 1 for k in range(BYTES))
    for off, n in strings:
        m[off:off + n + 1] = b'\1' * n + b'\0'
    return m


def cparams(params):
    out = []
    for name, (kind, t, n) in params:
        c = CTYPE[t]
        if kind == 'val':
            out.append((name, c))
        elif kind in CSTR:
            out.append((name, 'const char *'))
        else:
            out.append((name, ('' if kind in WRITE else 'const ') + c + ' *'))
            if kind in SPAN:
                out.append((name + '_len', 'size_t'))
    return out


def split(params, args):
    a = iter(args)
    return {name: (next(a), next(a)) if p[0] in SPAN else (next(a),) for name, p in params}


def checks(params, args, mem):
    """The checks 1 to 5 that the call breaks: a set of (number, names)."""
    bad, ranges = set(), []
    for name, v in split(params, args).items():
        kind, t, n = dict(params)[name]
        if kind == 'val':
            continue
        if v[0] == 0:
            if kind in NONNULL:
                bad.add((1, (name,)))
            continue
        if kind in CSTR:
            o = v[0] - BASE
            count, size = mem.index(0, o) - o, 1
        else:
            count, size = v[1] if kind in SPAN else n if kind in ('ar', 'aw') else 1, SIZE[t]
        if count * size > PTRDIFF_MAX:
            bad.add((2, (name,)))
        if v[0] + count * size > TOP:
            bad.add((3, (name,)))
        if count and v[0] % size:
            bad.add((5, (name,)))
        if kind != 'opt' and count:
            ranges.append((name, kind, 'u8' if kind in CSTR else t, v[0], v[0] + count * size))
    for i, a in enumerate(ranges):
        for b in ranges[:i]:
            both = a[1] in SPAN | CSTR and b[1] in SPAN | CSTR and a[2] == b[2]
            if a[3] < b[4] and b[3] < a[4] and (a[1] in WRITE or b[1] in WRITE) and not both:
                bad.add((4, (b[0], a[0])))
    return bad


def run(params, args, mem):
    """The body that body() writes: returns the result and changes mem."""
    v = split(params, args)
    sel, at = v['sel'][0], v['at'][0]
    P = [(n, p) for n, p in params if p[0] != 'val']
    count = {n: v[n][1] if p[0] in SPAN else p[2] if p[0] in ('ar', 'aw') else 1 for n, p in P}
    for n, p in P:
        if p[0] in CSTR and v[n][0]:
            o = v[n][0] - BASE
            count[n] = mem.index(0, o) - o
    early = {n: bytes(mem[v[n][0] - BASE:v[n][0] - BASE + SIZE[p[1]]]) for n, p in P if p[0] == 'opt' and v[n][0]}
    out = []
    for n, (kind, t, _) in P:
        size, e = SIZE[t], (v['e_' + n][0] % 2**(8 * SIZE[t])).to_bytes(SIZE[t], 'little')
        if v[n][0] == 0:
            out += [77, 77]
            continue
        k = at if kind in SPAN | CSTR | {'ar', 'aw'} else 0
        if k >= count[n]:
            out += [count[n], 3]
            continue
        o = v[n][0] - BASE + k * size
        if kind in WRITE:
            mem[o:o + size] = e
        x = early.get(n) or bytes(mem[o:o + size])
        out += [count[n], 1 if t == 'byte' or (x[0] if t == 'bool' else x == e) else 2]
    return out[sel] if sel < len(out) else 99


def source(fn, params):
    """The function in Pank. Result 2k is the count of the k-th pointer parameter (77: None), 2k+1 is 1 when the element `at` is e_ (after a write of e_), 2 when it is not, 3 when there is none."""
    sig, body, k = [], [], 0
    for n, (kind, t, N) in params:
        ty = {'val': t, 'opt': f'Option<{t}>', 'rr': f'ref<read,{t}>', 'rw': f'ref<write,{t}>', 'ar': f'ref<read,Array<{t},{N}>>', 'aw': f'ref<write,Array<{t},{N}>>', 'os': f'Option<span<read,{t}>>',
              'ow': f'Option<span<write,{t}>>', 'ns': f'span<read,{t}>', 'nw': f'span<write,{t}>', 'oc': 'Option<span<read,u8>>', 'nc': 'span<read,u8>'}[kind]
        sig.append(('nonnull ' if kind in NONNULL else '') + ('cstr ' if kind in CSTR else '') + f'{n}: {ty}')
        if kind == 'val':
            continue
        eq = lambda x: 'usize(1)' if t == 'byte' else f'if ({x}) {{ usize(1) }} else {{ usize(2) }}' if t == 'bool' else f'if ({x} == e_{n}) {{ usize(1) }} else {{ usize(2) }}'
        w = kind in WRITE

        def view(s):
            return (f'if (at < len({s})) {{ ' + (f'store(element({s}, at), e_{n}); ' if w else '') + f'if (sel == usize({2 * k})) {{ len({s}) }} else {{ {eq(f"read(element({s}, at))")} }} }} else {{ if (sel == usize({2 * k})) {{ len({s}) }} else {{ usize(3) }} }}')
        one = lambda x: f'if (sel == usize({2 * k})) {{ usize(1) }} else {{ {eq(x)} }}'
        if kind == 'opt':
            b = f'match {n} {{ None => {{ usize(77) }}, Some(v) => {{ {one("v")} }}, }}'
        elif kind in ('os', 'ow', 'oc'):
            b = f'match {n} {{ None => {{ usize(77) }}, Some(s) => {{ {view("s")} }}, }}'
        elif kind in ('ns', 'nw', 'nc'):
            b = view(n)
        elif kind in ('ar', 'aw'):
            b = f'{{ let s = array_span({n}); {view("s")} }}'
        else:
            b = '{ ' + (f'store({n}, e_{n}); ' if w else '') + one(f'read({n})') + ' }'
        body.append(f'let r{k} = {b};')
        k += 1
    last = 'usize(99)'
    for j in reversed(range(k)):
        last = f'if (sel < usize({2 * j + 2})) {{ r{j} }} else {{ {last} }}'
    return f'export(c) fn {fn}({", ".join(sig)}) -> usize {{\n    ' + '\n    '.join(body) + f'\n    {last}\n}}\n'
