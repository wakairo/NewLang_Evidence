"""report.py  results/ の結果から、1本ごとの判定と時間の表 results/PER_PROGRAM.md を作る。"""
import json, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
cols = [('base', 'main 73012644'), ('cand1', '候補1 7b8cc925'), ('cand2', '候補2 b2d27d0b'), ('main2', '採用 main 64ecc574'), ('final', '試作 138c6f5c')]
res = {d: json.loads((root / 'results' / d / 'result.json').read_text()) for d, _ in cols}
hit = {d: {l.split('\t')[0]: l.split('\t')[2] for l in (root / 'results' / d / 'negative.tsv').read_text().splitlines()[1:]} for d, _ in cols}
out = ['# 1本ごとの判定と時間', '', '各欄は「判定、検査の秒、検査の最大メモリ(MB)」。小さい物のメモリは、測る道具の下限（約15MB）が出ている。診断の全文と、Cを書くまでの時間は `results/*/result.json` にある。']
for group, title in (('pos', '正しい例'), ('neg', '悪い例')):
    out += ['', f'## {title}', '', '| 番号 | ' + ' | '.join(t for _, t in cols) + ' |', '|---' * (len(cols) + 1) + '|']
    for n in sorted(res['main2'][group]):
        cells = []
        for d, _ in cols:
            r = res[d][group][n]
            verdict = ('通った' if r['ok'] else '**断られた**') if group == 'pos' else hit[d][n]
            cells.append(f"{verdict} {r['check']['seconds']} {r['check']['mb']}")
        out.append(f'| {n} | ' + ' | '.join(cells) + ' |')
(root / 'results' / 'PER_PROGRAM.md').write_text('\n'.join(out) + '\n')
