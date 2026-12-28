"""配列を持つstructの、書ける ref を渡す再帰の乱数（#2557、第20回）。

  python3 write_fuzz.py NEWLANGC 本数 種

2つの関数が、2つの持ち主 `o` と `p`（同じ物のこともある）を渡し合い、配列を長さの違う物に替え、欄と要素を書く。
確かめた後に、書込み、入替え、呼出しをはさんで使う所を混ぜる。受理した物は、生成したCを ASan/UBSan で動かす。
正しい物は断られてもよい。見るのは、受理した物が壊れないことだけ。"""
import collections, random, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

HEAD = """struct Own { items: HeapArray<usize>, tag: usize }
fn at(s: span<read,usize>, i: usize) -> usize { if (i < len(s)) { read(element(s, i)) } else { usize(0) } }
"""

def program(R):
    fresh = [0]
    write = [True, R.random() < .7]
    def name(k): fresh[0] += 1; return f'{k}{fresh[0]}'
    def swap(x): h = name('h'); return f'match try_heap_array<usize>(usize({R.choice([0, 1, 1, 2, 5])})) {{ None => {{ unit }}, Some({h}) => {{ release_heap(replace({x}@items, {h})); }}, }};'
    def call(me):
        a, b = (['o', 'p'] if R.random() < .6 or not write[1] else R.choice([['p', 'o'], ['o', 'o']]))
        return f'f{R.choice([me, 1 - me])}({a}, {b}, {R.choice(["i", "i", "usize(0)", "usize(1)"])}, n - usize(1));'
    def middle(me):
        x = R.choice(['o', 'p']) if write[1] else 'o'
        return R.choice([lambda: '', lambda: call(me), lambda: call(me), lambda: swap(x),
                         lambda: f'store({x}@tag, usize({R.randrange(3)}));',
                         lambda: f'if (usize(0) < len(array_span({x}@items))) {{ store(element(array_span({x}@items), usize(0)), usize({R.randrange(3)})); }} else {{ unit }};'])()
    def piece(me):
        x = R.choice(['o', 'p']); v = name('v'); mid = ' '.join(middle(me) for _ in range(R.choice([0, 1, 1, 2])))
        i = R.choice(['i', 'usize(0)', 'usize(1)'])
        return R.choice([
            lambda: f'let {v} = if ({i} < len(array_span({x}@items))) {{ {mid} read(element(array_span({x}@items), {i})) }} else {{ usize(0) }};',
            lambda: f'let {v} = if (read({x}@tag) != usize(0)) {{ {mid} usize(9) / read({x}@tag) }} else {{ usize(0) }};',
            lambda: f'let {v} = {{ let s{v} = array_span({x}@items); {mid} at(s{v}, {i}) }};',
            lambda: f'let {v} = if ({i} < len(array_span({x}@items))) {{ let e{v} = element(array_span({x}@items), {i}); {mid} read(e{v}) }} else {{ usize(0) }};',
            lambda: f'let {v} = if (usize(0) < len(array_span({x}@items))) {{ let e{v} = element(array_span({x}@items), usize(0)); if (read(e{v}) != usize(0)) {{ {mid} usize(9) / read(element(array_span({x}@items), usize(0))) }} else {{ usize(0) }} }} else {{ usize(0) }};' if R.random() < .3 else f'let {v} = {{ let c{v} = {x}@tag; {mid} if (read(c{v}) != usize(0)) {{ usize(9) / read(c{v}) }} else {{ usize(1) }} }};',
            lambda: mid])()
    out = HEAD
    for me in range(2):
        body = ' '.join(piece(me) for _ in range(R.choice([1, 2, 3])))
        out += (f'fn f{me}(o: ref<write,Own>, p: ref<{"write" if write[1] else "read"},Own>, i: usize, n: usize) -> usize {{ '
                f'if (n == usize(0)) {{ {swap("o") if R.random() < .3 else ""} return i; }} else {{ unit }}; {body} {call(me)} i }}\n')
    pairs = ['wa, wb', 'wb, wa', 'wa, wa']
    runs = ' '.join(f'f{R.randrange(2)}({R.choice(pairs)}, usize({R.randrange(3)}), usize({R.choice([1, 2, 3, 5])}));' for _ in range(4))
    if R.random() < .4:
        runs = '{ let t = array_span(wa@items); ' + f'f0(wb, {"wb" if R.random() < .5 else "wa"}, usize(1), usize(3)); at(t, usize(1)); }}; ' + runs
    return out + ('fn go(a: HeapArray<usize>, b: HeapArray<usize>) -> unit { let x = Own { items: a, tag: usize(1) }; let y = Own { items: b, tag: usize(2) }; '
                  'loan_write(x) { |wa| loan_write(y) { |wb| ' + runs + ' unit } }; let Own { items: ia, tag: ta } = x; let Own { items: ib, tag: tb } = y; release_heap(ia); release_heap(ib); }\n'
                  'fn main() -> unit { match try_heap_array<usize>(usize(2)) { None => { unit }, Some(a) => { match try_heap_array<usize>(usize(3)) { None => { release_heap(a); }, Some(b) => { go(a, b) }, } }, } }\n')

def one(a):
    k, seed = a; text = program(random.Random(seed))
    with tempfile.TemporaryDirectory() as d:
        open(d + '/a.nl', 'w').write(text)
        r = subprocess.run([k, d + '/a.nl'], capture_output=True, text=True)
        if r.returncode:
            return seed, '断る ' + (re.findall(r'error\(\w+\)\[([^]]+)', r.stderr) or ['?'])[0], r.stderr
        open(d + '/a.c', 'w').write(r.stdout)
        b = subprocess.run(['gcc-14', '-std=c17', '-O1', '-w', '-fsanitize=address,undefined', '-fno-sanitize-recover=all', d + '/a.c', '-o', d + '/a'], capture_output=True, text=True)
        if b.returncode: return seed, 'Cにならない', b.stderr[:300]
        try: r = subprocess.run([d + '/a'], capture_output=True, text=True, timeout=5)
        except subprocess.TimeoutExpired: return seed, '長い', ''
        if 'recursion limit' in r.stderr: return seed, '長い', ''
        return (seed, '受理', '') if not r.returncode else (seed, '壊れた実行', r.stderr[:300])

if __name__ == '__main__':
    k, n, s = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); c = collections.Counter(); shown = 0
    with ThreadPoolExecutor(4) as pool:
        for seed, what, more in pool.map(one, [(k, s + i) for i in range(n)]):
            c[what] += 1
            if what in ('壊れた実行', 'Cにならない') or '?' in what or 'UNSUPPORTED' in what:
                shown += 1
                if shown < 6: print(seed, what, more[:300])
    print(dict(c.most_common()))
