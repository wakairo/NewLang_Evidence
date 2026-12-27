"""再帰と、呼出しの答えの使い回しの組合せの乱数（#2557、第19回）。

  python3 reuse_fuzz.py RECFUZZのある場所 使い回す版 使い回さない版 本数 種

Fの recfuzz.py の読み書きと、輪に入る呼出しを、同じ普通の関数の呼出しに置き換える。
同じ関数を何度も呼ぶので、答えが使い回される。2つの版の判定と診断が同じで、受理した物が
（別の実行器でも、ASan/UBSan で組んだCでも）正しく終わることを見る。使い回さない版は
-DNEWLANG_REUSE_ANSWERS=OFF で組む。"""
import collections, random, re, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, sys.argv[1])
import recfuzz as z

HELPERS = """fn rd(p: ref<read,usize>) -> usize { read(p) }
fn st(p: ref<write,usize>, v: usize) -> unit { store(p, v) }
fn sr(p: ref<write,usize>, q: ref<read,usize>, v: usize) -> usize { store(p, v); read(q) }
"""

def rewrite(source, seed):
    R = random.Random(seed)
    some = lambda new: lambda m: m.expand(new) if R.random() < .8 else m.group()
    P = r'((?:element\(\w+, usize\(\d+\)\)|[pq]))'
    source = re.sub(r'store\(' + P + r', ([^;]+)\); let (\w+) = read\(' + P + r'\);',
                    some(r'let \3 = sr(\1, \4, \2);'), source)
    source = re.sub(r'read\(' + P + r'\)', some(r'rd(\1)'), source)
    source = re.sub(r'store\(' + P + r', ([^;]+)\);', some(r'st(\1, \2);'), source)
    cut = source.index('fn main()')
    heads = re.findall(r'fn f(\d+)\(([^)]*)\)', source[:cut])
    wrap = ''.join(f"fn w{j}({p}) -> usize {{ f{j}({', '.join(re.findall(r'(\w+):', p))}) }}\n" for j, p in heads)
    return HELPERS + source[:cut] + wrap + re.sub(r'\bf(\d+)\(', some(r'w\1('), source[cut:])

def one(a):
    on, off, seed = a
    P = z.make(seed); r, G = z.execute(P)
    if r == 'long': return seed, '長い', ''
    if r == 'ok': P['end'] = G
    text = rewrite(z.prints(P), seed)
    with tempfile.TemporaryDirectory() as d:
        v = [subprocess.run([k, '--check', '/dev/stdin'], input=text, capture_output=True, text=True) for k in (on, off)]
        if (v[0].returncode, v[0].stderr) != (v[1].returncode, v[1].stderr):
            return seed, '判定が違う', v[0].stderr[:200] + ' | ' + v[1].stderr[:200]
        if v[0].returncode:
            return seed, '断る ' + re.search(r'\[([^]]*)\]', v[0].stderr)[1], ''
        c, m = z.cc(on, text, d)
    return (seed, '誤受理' if r == 'bad' else '受理', '') if c == 'ok' else (seed, c, m[:300])

if __name__ == '__main__':
    on, off, n, s = sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]); c = collections.Counter()
    with ProcessPoolExecutor(4) as p:
        for seed, w, m in p.map(one, [(on, off, s + j) for j in range(n)], chunksize=8):
            c[w] += 1
            if w != '受理' and w != '長い' and not w.startswith('断る') and c[w] < 5: print('!!!', w, '種', seed, m)
    for w, x in c.most_common(): print(x, w)
