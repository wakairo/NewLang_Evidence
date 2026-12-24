"""変更量。python3 -I count.py ROOT。空行とコメントだけの行を除き、diff の追加＋削除を数える。字句は言語共通の簡単な切り方。"""
import difflib, pathlib, re, sys
R = pathlib.Path(sys.argv[1])
TOK = re.compile(r'\w+|->|==|&&|\|\||::|[^\w\s]')
def load(fs):
    out = []
    for f in fs:
        t = re.sub(r'/\*.*?\*/', '', (R / f).read_text(), flags=re.S)
        out.append([l.strip() for l in t.splitlines() if l.strip()])
    return out
def strip_checks(ls):
    t = '\n'.join(ls)
    t = re.sub(r'^CHECK\(.*\n?', '', t, flags=re.M)
    t = re.sub(r'^let (\w+) = loan_read\(life\) \{ \|s\| (?:next|prev)_payload\(.*\nassert\(\1 == .*\n?', '', t, flags=re.M)
    t = re.sub(r'^let (\w+) = loan_read\(life\) \{ \|s\|\nlet r = [^\n]*\nmatch read\(r@\w+\) \{\nNone => \{ u8\(0\) \},\nSome\(q\) => [^\n]*\n\}\n\};\nassert\(\1 == .*\n?', '', t, flags=re.M)
    t = re.sub(r'^assert\(.*\n?', '', t, flags=re.M)
    return [l for l in t.splitlines() if l]
def d(a, b):
    n = lambda x, y: sum((i2 - i1) + (j2 - j1) for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, x, y, autojunk=False).get_opcodes() if tag != 'equal')
    toks = lambda ls: TOK.findall('\n'.join(ls))
    return n(a, b), n(toks(a), toks(b))
SETS = {'C直接': ('c/{}/direct.c',), 'C分割': ('c/{}/list.h', 'c/{}/list.c', 'c/{}/client.c'), 'Pank直接': ('pank/{}/direct.nl',), 'Pank関数': ('pank/{}/fn.nl',)}
print('実装\t全行\t全字句\t変更\t行\t字句\t行(確認を除く)\t字句(確認を除く)')
for name, fs in SETS.items():
    base = load(f.format('base') for f in fs); size = sum(map(len, base)); tk = sum(len(TOK.findall('\n'.join(x))) for x in base)
    for ch in ('ch1', 'ch2'):
        new = load((f.format(ch) if not (ch == 'ch2' and 'fn.nl' in f) else 'pank/ch2/fn_va.nl') for f in fs)
        full = [sum(x) for x in zip(*(d(a, b) for a, b in zip(base, new)))]; cut = [sum(x) for x in zip(*(d(strip_checks(a), strip_checks(b)) for a, b in zip(base, new)))]
        print(name, size, tk, ch + ('(V-a, 未通過)' if ch == 'ch2' and name == 'Pank関数' else ''), *full, *cut, sep='\t')
