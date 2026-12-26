"""count.py: what p1.nl and p2.nl do with the input, counted in the source.
- pairs: places where a position is used together with an input (the input is b, or w
  and v, which are parts of b). Taking: element or subspan. Passing: a call with both.
- reads and writes of memory, and which of them stand on an assert."""
import re
SPAN = {'b', 'w', 'v'}
def args(s, i):
    """The arguments of the call whose ( is at i."""
    d, a, out = 0, i + 1, []
    for j in range(i, len(s)):
        if s[j] in '([{': d += 1
        if s[j] in ')]}':
            d -= 1
            if d == 0: return [x.strip() for x in out + [s[a:j]]]
        if s[j] == ',' and d == 1: out.append(s[a:j]); a = j + 1
for f in ['p1.nl', 'p2.nl']:
    s = re.sub(r'(?<=\w),(?=\w)', ';', re.sub(r'//[^\n]*', '', open(f).read()))  # span<read;u8>
    sig = {m[1]: args(s, m.end() - 1) for m in re.finditer(r'(?<!extern\(c\) )fn (\w+)\(', s)}
    pos = {n: [i for i, p in enumerate(ps) if re.search(r': usize$', p)] for n, ps in sig.items() if any('span<' in p and 'u8' in p for p in ps)}
    # Not places in the input: how much of it, and other limits.
    LIMIT = {'last_len', 'max_headers', 'n', 'size'}
    both = {n: [i for i in ix if sig[n][i].split(':')[0].replace('nonnull ', '') not in LIMIT] for n, ix in pos.items()}
    both = {n: ix for n, ix in both.items() if ix}
    body = {m[1]: m[0] for m in re.finditer(r'fn (\w+)\(.*?(?=\n(?:export\(c\) )?(?:fn|sum|struct) |\Z)', s, re.S)}
    take = const = passing = 0; where = {}
    for n, t in body.items():
        t = t[t.index('{'):] if '{' in t else t
        for m in re.finditer(r'\b(\w+)\(', t):
            a = args(t, m.end() - 1)
            if m[1] in ('element', 'subspan') and a[0] in SPAN:
                if re.fullmatch(r'usize\(\d+\)', a[1]): const += 1
                else: take += 1; where.setdefault(n, []).append(m[1])
            elif m[1] in both and a[0] in SPAN and not re.fullmatch(r'usize\(\d+\)', a[both[m[1]][0]]): passing += 1
    lines = [l for l in s.split('\n') if l.strip()]
    print(f'{f}: {len(lines)} lines of code, {len(sig)} functions')
    print(f'  pairs of a position and the input: {take} taken with element or subspan (and {const} at a constant place), {passing} passed on in calls; {len(both)} functions take both; {sum(sum("span<" in p and "u8" in p for p in ps) > 1 for ps in sig.values())} functions have two inputs')
    print(f'  asserts: {len(re.findall(r"assert[(]", s))}; in ' + ', '.join(f'{n} {len(re.findall("assert[(]", t))}' for n, t in body.items() if 'assert(' in t))
    print(f'  calls of char_at: {len(re.findall(r"char_at[(]", s)) - (1 if "fn char_at" in s else 0)}, of next: {len(re.findall(r"(?<!@)next[(]", s)) - (1 if "fn next" in s else 0)}')
    print('  taken in: ' + ', '.join(f'{n} {len(w)}' for n, w in where.items()))
    print(f'  other element: {len(re.findall(r"element[(]", s)) - sum(w.count("element") for w in where.values()) - const} ; C helpers called: {len(re.findall(r"phr_put_[a-z]+[(]", s)) - len(re.findall(r"fn phr_put_", s))}')
