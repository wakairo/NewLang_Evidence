"""judge.py RESULT_DIR...  判定の表と本数を出す。負例の「目的の診断」は、診断の番号と行（呼出しをたどる note の行を含む）の両方で決める。"""
import collections, json, pathlib, re, statistics, sys
root = pathlib.Path(__file__).resolve().parent.parent
rows = [l.split('\t') for l in (root / 'expected_negative.tsv').read_text().splitlines()[1:]]
RECURSIVE = set('L02 L04 L05 S06 S07 S17 S19 S22 S33'.split())
CODES = {'範囲の外': r'SPAN-', '桁あふれ': r'(INTEGER-ARITHMETIC|USIZE-\w+)-PRECISION', '0割り': r'INTEGER-ARITHMETIC-PRECISION',
         '二重の解放': r'P3-USE-AFTER-CONSUME', '漏れ': r'P5-SCOPE-OBLIGATION', '終わった後の使用': r'P3-(USE-AFTER-CONSUME|STALE)',
         '入替えの後の古い範囲': r'HEAP-ARRAY-IN-USE', '入替えの後の古い長さ': r'SPAN-'}
# 漏れは、残った値の block の出口の行に出る。N25 は、同じ誤りがもう1か所にある。
ALSO = {'N05': {57}, 'N17': {62}, 'N22': {100}, 'N27': {819}, 'N30': {179}, 'N25': {555}}
def diagnostics(text):
    found = []
    for line in text.splitlines():
        m = re.match(r'\S*?:(\d+):\d+-\d+:\d+: (error\(\w+\)\[([\w-]+)\]|note: while checking)', line)
        if m and m[3]: found.append([m[3], {int(m[1])}])
        elif m and found: found[-1][1].add(int(m[1]))
    return found
def hit(name, kind, line, text):
    return any(re.match(CODES[kind], code) and lines & ({line} | ALSO.get(name, set())) for code, lines in diagnostics(text))
def span(rs, what):
    v = [r[what] for r in rs]
    return f"{len(v)}本 時間 中央値 {statistics.median(x['seconds'] for x in v):.3f}s 最大 {max(x['seconds'] for x in v):.3f}s、メモリ 最大 {max(x['mb'] for x in v)}MB" if v else 'なし'
for d in map(pathlib.Path, sys.argv[1:]):
    res = json.loads((d / 'result.json').read_text()); pos, neg = res['pos'], res['neg']
    ok = {n for n, r in pos.items() if r['ok']}
    print(f"## {d.name}\n正しい例 通った {len(ok)}/{len(pos)}、大きい物 {sum(n[0] == 'L' for n in ok)}/6、再帰を除く {len(ok - RECURSIVE)}/{len(set(pos) - RECURSIVE)}")
    print('検査は通ったが、その先で落ちた:', sum(r['check']['exit'] == 0 and n not in ok for n, r in pos.items()))
    bad = {n: r for n, r in pos.items() if r['check']['exit'] != 0}
    print('断られた正しい例の最初の番号:', dict(collections.Counter(diagnostics(r['check']['text'])[0][0] for r in bad.values())))
    print('--errors=some の全部の番号:', dict(collections.Counter(c for r in bad.values() for c, _ in diagnostics(r['some']))))
    if neg:
        lines = ['番号\t種類\t判定\t最初の番号\t全部出した時']; tally = collections.Counter()
        for name, base, kind, line, rec, *_ in rows:
            r = neg[name]
            if r['check']['exit'] == 0: one = some = '受理'
            else:
                one = '目的の診断' if hit(name, kind, int(line), r['check']['text']) else '断っただけ'
                some = '目的の診断' if hit(name, kind, int(line), r['some']) else '断っただけ'
            tally[one] += 1; tally['some ' + some] += 1
            lines.append('\t'.join([name, kind, one, diagnostics(r['check']['text'])[0][0] if one != '受理' else '-', some]))
        (d / 'negative.tsv').write_text('\n'.join(lines) + '\n'); print('負例:', dict(tally))
    every = list(pos.values()) + list(neg.values())
    for what in ('check', 'emit'):
        print(what, '受理', span([r for r in every if r[what]['exit'] == 0], what), '／ 拒否', span([r for r in every if r[what]['exit'] != 0], what))
