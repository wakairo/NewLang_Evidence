"""持ち主を持つstructの読取り専用の ref を渡す再帰の乱数（#2557、第20回）。

  python3 owner_fuzz.py RECFUZZのある場所 NEWLANGC 本数 種

Fの recfuzz.py が作る再帰に、ref や span の全部を中に持つ持ち主の、読取り専用の ref `o` を足す。
書込みと呼出しの前に `o` の要素が0でないことを確かめ、後で確かめ直さずに割る所を混ぜる。
受理した物は、生成したCを ASan/UBSan で動かして、最後まで進むことと、`o` を見ない時と同じ中身を見る。"""
import collections, random, re, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, sys.argv[1])
import recfuzz as z

def rewrite(P, seed):
    R = random.Random(seed); n = [0]
    source = z.prints(P)
    def around(done, tail):
        n[0] += 1; i = n[0]; k = R.randrange(6)
        spot = R.choice([f'element(array_span(o@items), usize({k}))'] * 3 + ['o@tag'])
        div = f' let d{i} = usize(9) / read(e{i});'
        body = f'let e{i} = {spot}; if (read(e{i}) != usize(0)) {{ {done}{div} {tail} }} else {{ {done} {tail} }}'
        if 'tag' in spot: body = body.replace(f'let e{i} = {spot}; ', '').replace(f'read(e{i})', 'read(o@tag)')
        return f'if (usize({k}) < len(array_span(o@items))) {{ {body} }} else {{ {done} {tail} }}'
    def store(m): return around(m[0], 'unit') + ';' if R.random() < .06 else m[0]
    def call(m):
        done = f'let r0 = {m[2]};'
        return f'let {m[1]} = ' + around(done, 'r0') + ';' if R.random() < .12 else m[0]
    cut = source.index('fn main()'); head, main = source[:cut], source[cut:]
    head = re.sub(r'fn (f\d+)\(', r'fn \1(o: ref<read,Own>, ', head)
    head = re.sub(r'(?<!fn )\b(f\d+)\(', r'\1(o, ', head)
    head = re.sub(r'store\((?:[pq]|element\(\w, usize\(\d\)\)), [^;]+;', store, head)
    head = re.sub(r'let (\w+) = (f\d+\([^;]*\));', call, head)
    main = re.sub(r'\b(f\d+)\(', r'\1(o, ', main)
    items = re.search(r'let a = Array<usize,6>\{(.*?)\}; loan_write\(a\) \{ \|w\| let g = array_span\(w\);(.*) unit \} \}', main, re.S)
    values = re.findall(r'usize\(\d+\)', items[1])
    # a formal `p` can be the tag, so it can lie in a field of the owner as well
    fill = ' '.join(f'store(element(g, usize({i})), {v});' for i, v in enumerate(values))
    # what main knows of a heap element is not the point here
    main_text = re.sub(r'usize\(9\) / (\w+)', r'if (\1 != usize(0)) { usize(9) / \1 } else { usize(0) }', items[2])
    main_text = re.sub(r'read\(element\(g, (v\d+)\)\)', r'if (\1 < len(g)) { read(element(g, \1)) } else { usize(0) }', main_text)
    tag = R.randrange(6) if R.random() < .3 else None
    text = main_text
    if tag is not None:
        text = re.sub(r'(f\d+\(o, )element\(g, usize\(\d\)\)', r'\1o@tag', text, count=1)
    return ('struct Own { items: HeapArray<usize>, tag: usize }\n' + head +
            'fn main() -> unit { match try_heap_array<usize>(usize(6)) { None => { unit }, Some(h) => {\n'
            f'let a = Own {{ items: h, tag: usize({R.randrange(3)}) }}; loan_write(a) {{ |o| let g = array_span(o@items); '
            f'if (len(g) == usize(6)) {{ {fill} {text} unit }} else {{ unit }} }};\n'
            'let Own { items, tag } = a; release_heap(items); }, } }\n'), tag is None

def one(a):
    k, seed = a
    P = z.make(seed, 99 if seed % 4 else None); r, G = z.execute(P)  # 99: a right model
    if r == 'long': return seed, '長い', ''
    text, same = rewrite(P, seed)
    if r == 'ok' and same:
        P['end'] = G; text, _ = rewrite(P, seed)
    with tempfile.TemporaryDirectory() as d: c, m = z.cc(k, text, d)
    if c == 'no': return seed, '断る ' + m[m.find('[') + 1:m.find(']')], ''
    return (seed, '受理', '') if c == 'ok' else (seed, c, m[:300])

if __name__ == '__main__':
    k, n, s = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); c = collections.Counter()
    if n == 1: print(rewrite(z.make(s), s)[0]); sys.exit()
    with ProcessPoolExecutor(4) as p:
        for seed, w, m in p.map(one, [(k, s + j) for j in range(n)], chunksize=8):
            c[w] += 1
            if w != '受理' and w != '長い' and not w.startswith('断る') and c[w] < 5: print('!!!', w, '種', seed, m)
    for w, x in c.most_common(): print(x, w)
