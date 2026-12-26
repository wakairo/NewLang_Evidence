"""One function, many units: python3 table.py NEWLANGC [-v]
Every row is a function with a contract; every column is a unit or a command that the contract does not tell apart.
A cell: ok (values right when run), or the code and the line it names (f = in the function, c = at the call, m = no line of the unit)."""
import subprocess, sys, re, tempfile, os
N = os.path.abspath(sys.argv[1]); os.chdir(tempfile.mkdtemp())
UN = 'struct Zz { a: u8, b: bool }\nsum Zs { Zp, Zq(u8) }\nfn aa_unused(x: u8) -> u8 { x }\nfn zz_unused(x: Zz) -> u8 { x@a }\n'
def arr(t, v): return f'Array<{t},{len(v)}>{{{", ".join(f"{t}({x})" for x in v)}}}'
# name: (params, result type, body, element type, {label: (input, extra args, result, output)}, wrong)
R = [
 ('reverse (swap)', 's: span<write,u16>', 'usize', '''loop (lo = usize(0), hi = len(s)) {
 if (lo < hi) { let last = hi - usize(1);
 if (lo < last) { swap(element(s, lo), element(s, last)); continue(lo + usize(1), last); } else { break lo; }
 } else { break lo; } }''', 'u16', {'min': ([], '', 0, []), 'one': ([7], '', 0, [7]), 'usual': ([1, 2, 3], '', 1, [3, 2, 1])}),
 ('shift (read, store)', 's: span<write,u16>', 'usize', '''loop (i = usize(0)) {
 if (i < len(s)) { let j = i + usize(1);
 if (j < len(s)) { let v = read(element(s, j)); store(element(s, i), v); continue(j); } else { break i; }
 } else { break i; } }''', 'u16', {'min': ([], '', 0, []), 'one': ([7], '', 0, [7]), 'usual': ([1, 2, 3], '', 2, [2, 3, 3])}),
 ('swap ends (no loop)', 's: span<write,u16>', 'usize', '''let n = len(s);
 if (usize(1) < n) { swap(element(s, usize(0)), element(s, n - usize(1))); n } else { usize(0) }''', 'u16', {'min': ([], '', 0, []), 'one': ([7], '', 0, [7]), 'usual': ([1, 2, 3], '', 3, [3, 2, 1])}),
 ('sum of u8(byte)', 's: span<write,byte>', 'usize', '''loop (i = usize(0), t = usize(0)) {
 if (i < len(s)) { let v = u8(read(element(s, i))); if (v == u8(2)) { continue(i + usize(1), i); } else { continue(i + usize(1), t); }
 } else { break t; } }''', 'byte', {'min': ([], '', 0, []), 'one': ([7], '', 0, [7]), 'usual': ([1, 9, 2], '', 2, [1, 9, 2])}),
 ('WRONG last without a check', 's: span<write,u16>', 'usize', '''let n = len(s);
 let last = n - usize(1);
 store(element(s, last), u16(0)); last''', 'u16', {'min': ([], '', 0, []), 'one': ([7], '', 0, [0]), 'usual': ([1, 2, 3], '', 2, [1, 2, 0])}),
 ('WRONG reverse to hi', 's: span<write,u16>', 'usize', '''loop (lo = usize(0), hi = len(s)) {
 if (lo < hi) { let last = hi - usize(1);
 if (lo < last) { swap(element(s, lo), element(s, hi)); continue(lo + usize(1), last); } else { break lo; }
 } else { break lo; } }''', 'u16', {'min': ([], '', 0, []), 'one': ([7], '', 0, [7]), 'usual': ([1, 2, 3], '', 1, [3, 2, 1])}),
]
def lit(t, x): return f'byte(u8({x}))' if t == 'byte' else f'{t}({x})'
def run(cmd): return subprocess.run(cmd, capture_output=True, text=True)
def cell(src, mode, fn, use):
    open('p.nl', 'w').write(src); wrong = None
    r = run([N, '--check', 'p.nl'] if mode == 'check' else [N, '--emit-c-library', 'p', 'p.nl'] if mode == 'lib' else [N, 'p.nl'])
    if r.returncode:
        m = re.search(r'^(.*?):(\d+):\d+-.*?\[([\w-]+)\]', r.stderr); 
        if not m: return re.search(r'\[([\w-]+)\]', r.stderr)[1] + '@m'
        line = int(m[2]); text = src.split('\n')
        where = 'm' if m[1] != 'p.nl' else 'f' if fn[0] <= line <= fn[1] else 'c'
        return f'{m[3]}@{where}'
    if mode == 'emit':
        open('p.c', 'w').write(r.stdout)
        g = run(['gcc-14', '-std=c17', '-O2', '-Wall', '-Wextra', '-Werror', '-fsanitize=address,undefined', 'p.c', '-o', 'p'])
        return 'ok' if not g.returncode and not run(['./p']).returncode else 'BAD RUN ' + g.stderr[:80]
    return 'ok'
def unit(name, row, label, how, extra, mark):
    ps, rt, body, t = row[1:5]
    text = f'{mark}fn {name}({("nonnull " if mark else "") + ps}) -> {rt} {{\n{body} }}\n'
    pre = UN if extra else ''
    first = pre.count('\n') + 1; fn = (first, first + text.count('\n') - 1)
    src = pre + text
    if label is None: return src + how, fn
    inp, args, res, out = row[5][label]
    a = f'Array<{t},{len(inp)}>{{{", ".join(lit(t, x) for x in inp)}}}'
    call = name
    if how == 'via': src += f'fn through({ps}) -> {rt} {{ {name}(s) }}\n'; call = 'through'
    chk = ''.join(f'let v{i} = loan_read(a) {{ |r| read(element(array_span(r), usize({i}))) }};\n' + (f'let w{i} = byte(u8({x})); assert(v{i} == w{i});\n' if 0 else '' if t == 'byte' else f'assert(v{i} == {lit(t, x)});\n') for i, x in enumerate(out))
    src += f'fn main() -> unit {{\nlet a = {a};\nlet n = loan_write(a) {{ |r| {call}(array_span(r)) }};\nassert(n == usize({res}));\n{chk}unit }}\n'
    return src, fn
cols = []
for mark in ('', 'export(c) '):
    m = 'E ' if mark else ''
    cols += [(m + 'def', None, '', 0, mark, 'work', ('check', 'lib') if mark else ('check',)), (m + 'def+empty main', None, 'fn main() -> unit { unit }\n', 0, mark, 'work', ('check', 'lib') if mark else ('check', 'emit'))]
    for l in ('min', 'one', 'usual'):
        cols += [(f'{m}call {l}', l, 'direct', 0, mark, 'work', ('check', 'emit', 'lib') if mark else ('check', 'emit'))]
    cols += [(f'{m}via one', 'one', 'via', 0, mark, 'work', ('check', 'emit')), (f'{m}one, renamed a', 'one', 'direct', 0, mark, 'a_work', ('check', 'emit')), (f'{m}one, renamed z', 'one', 'direct', 0, mark, 'z_work', ('check', 'emit')), (f'{m}one, unrelated', 'one', 'direct', 1, mark, 'work', ('check', 'emit'))]
print('| unit | command | ' + ' | '.join(r[0] for r in R) + ' |\n|' + '---|' * (len(R) + 2))
for c in cols:
    for mode in c[6]:
        cells = [cell(*(lambda s: (s[0], mode, s[1], c))(unit(c[5], r, c[1], c[2], c[3], c[4]))) for r in R]
        print(f'| {c[0]} | {mode} | ' + ' | '.join(cells) + ' |')
