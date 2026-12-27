#!/usr/bin/env python3
"""Copies the ACSL that stands in shelf.nl (`//@` lines) into the C that the Pank compiler wrote.

  //@@ ...  text for the whole file (predicates);
  //@  ...  directly above `fn`: its contract; directly above `loop`: its loop annotation.
Pank names (parameters, let, loop variables, struct fields, struct names) are translated to the names
in the C file. The C code itself stays as it is, except for the edits listed in EDITS below.
Usage: annotate.py shelf.nl port.c annotated.c"""
import re, sys
src, c = open(sys.argv[1]).read(), open(sys.argv[2]).read()
def die(m): sys.exit('annotate: ' + m)
def body_end(t, i):                       # index after the brace that closes the one at t[i]
    d = 0
    for j in range(i, len(t)):
        d += (t[j] == '{') - (t[j] == '}')
        if d == 0: return j + 1
    die('braces')
# --- structs
cstruct = {}
for m in re.finditer(r'typedef struct \{ ((?:\w+ f\d+; )+)\} (nl_type_\d+);', c):
    cstruct.setdefault(tuple(re.findall(r'(\w+) f\d+;', m[1])), []).append(m[2])
CT = {'usize': 'size_t', 'u8': 'uint8_t', 'i32': 'int32_t', 'u32': 'uint32_t', 'u64': 'uint64_t', 'bool': '_Bool'}
fields, names = {}, {}
for m in re.finditer(r'(?m)^struct (\w+) \{([^}]*)\}', src):
    fs = re.findall(r'(\w+): (\w+)', m[2])
    hit = cstruct.get(tuple(CT[t] for _, t in fs), [])
    if len(hit) != 1: die('struct ' + m[1])
    names[m[1]] = hit[0]
    for i, (f, _) in enumerate(fs):
        if fields.get(f, i) != i: die('field %s has two places' % f)
        fields[f] = i
def words(text, table):
    text = re.sub(r'(?<![\w\\])(?<!->)(?<!\.)([A-Za-z_]\w*)', lambda m: table.get(m[1], m[1]), text)
    return re.sub(r'\.(\w+)', lambda m: '.f%d' % fields[m[1]] if m[1] in fields else m[0], text)
def acsl(lines, table): return '/*@ ' + '\n    '.join(words(l, table) for l in lines) + ' */\n'
# --- C functions
cf = []
for m in re.finditer(r'(?m)^static \w+ (nl_fn_\d+)\(([^;{]*)\)\n\{', c):
    e = body_end(c, m.end() - 1); b = c[m.end():e]
    kinds = [re.sub(r'^const |const$|\*const$|_span_type_\d+$|\s', '', re.sub(r'nl_local_\d+$', '', x.strip()).strip()) for x in m[2].split(',')]
    cf.append(dict(kinds=kinds, name=m[1], params=re.findall(r'(nl_local_\d+)', m[2]), at=m.start(), body=m.end(), end=e,
                   lits=set(map(int, re.findall(r'UINTMAX_C\((\d+)\)', b))), loops=[m.end() + x.start() for x in re.finditer(r'(?m)^ *for \(;;\) \{', b)]))
glob, ins, seen = [], [], {}
glob = [m[1] for m in re.finditer(r'(?m)^//@@ ?(.*)$', src)]
for m in re.finditer(r'(?m)((?:^//@(?!@).*\n)*)^(?:export\(c\) )?fn (\w+)\((.*)\) -> .*\{\n', src):
    e = body_end(src, m.end() - 2); raw = src[m.end():e]
    params = re.findall(r'(\w+): (?:span|ref|usize|u8|[A-Z]\w*)', m[3])
    code = re.sub(r'//.*', lambda x: x[0] if x[0].startswith('//@') else '', raw)
    plain = re.sub(r'//.*', '', code)
    lits = {int(x) for x in re.findall(r'\b(?:usize|i32)\((\d+)\)', plain)}
    want = []
    for a, b in re.findall(r'\w+: (?:(span<\w+|ref)[^>]*>|(\w+))', m[3]):
        want.append('nl_' + a[5:] if a.startswith('span') else 'size_t' if a else CT.get(b) or names[b])
    hit = [f for f in cf if f['kinds'] == want and lits <= f['lits'] and f['lits'] - lits <= {0, 1}]
    exact = [f for f in hit if f['lits'] == lits]
    hit = exact if len(exact) == 1 else hit
    if len(hit) != 1: die('function %s %s %s matches %s' % (m[2], want, lits, [(f['name'], f['kinds'], f['lits']) for f in (hit or cf)]))
    f = hit[0]
    if f['name'] in seen: die('%s and %s are the same C function' % (m[2], seen[f['name']]))
    seen[f['name']] = m[2]
    names[m[2]] = f['name']
    base = int(f['params'][0].split('_')[-1]); n = base + len(params)
    table = dict(names); table.update(zip(params, f['params']))
    if m[1]: ins.append((f['at'], acsl(re.findall(r'(?m)^//@ ?(.*)$', m[1]), table)))
    k = 0
    for t in re.finditer(r'((?:^ *//@.*\n)*)(^.*?)\bloop \(((?:\w+ = .*?)(?:, \w+ = .*?)*)\) \{$|\blet (\w+) =|\blet (\w+) \{([^}]*)\} =', code, re.M):
        if t[4]: new = [t[4]]
        elif t[5]: new = [x.split(':')[-1].strip() for x in t[6].split(',')]
        else:
            new = re.findall(r'(\w+) = ', t[3])
            if t[1]:
                at = f['loops'][k]; carry = []
                for x in re.findall(r'(?m)^ *(?:const )?\w+ (nl_loop_carry_\w+) = ', c[f['body']:at]): carry.append(x)
                tb = dict(table); tb.update(zip(new, carry[-len(new):]))
                ins.append((at, acsl(re.findall(r'(?m)^ *//@ ?(.*)$', t[1]), tb)))
            k += 1
        for x in new: table[x] = 'nl_local_%d' % n; n += 1
    if k != len(f['loops']): die('loops of ' + m[2])
first = c.index('static ', c.rindex('typedef struct')); first = c.index('\n', c.rindex('typedef struct', 0, first)) + 1
stubs = re.sub(r'\bItem\b', names['Item'], open(sys.path[0] + '/stubs.h').read())
ins.append((first, '/*@ ' + '\n    '.join(words(l, names) for l in glob) + ' */\n' + stubs))
out = c
for at, text in sorted(ins, key=lambda x: -x[0]): out = out[:at] + text + out[at:]
# --- EDITS: every stop has to be unreachable; the C library is replaced by the contracts in stubs.h
out, a = re.subn(r'( *)fputs\("NewLang: assertion failed.*', r'\1//@ assert no_stop: \\false;', out)
out = re.sub(r'default: abort\(\);', r'default: { /*@ assert no_stop: \\false; */ abort(); }', out)
out = re.sub(r'\bmemmove\(', 'pf_copy(', out)
out = re.sub(r'\bnl_try_heap_array\(&', 'pf_try(&', out)
out = re.sub(r'(?m)^( +)nl_release_heap\(', r'\1pf_release(', out)
out = re.sub(r'(?m)^#error.*$', '', out)
out = re.sub(r'union \{ (\w+ some;) \};', r'struct { \1 };', out)   # a union with one member
out = out[:out.index('static _Noreturn void nl_refuse')]
open(sys.argv[3], 'w').write(out)
print('%d functions, %d asserts of the source to refute' % (len(seen), a))
print(' '.join('%s=%s' % x for x in sorted((v, k) for k, v in seen.items())))
