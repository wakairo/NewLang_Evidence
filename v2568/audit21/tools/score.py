"""記録から表を作る。python3 score.py ROOT [トークンの表 tokens.json]"""
import json, pathlib, statistics as st, sys, re
R = pathlib.Path(sys.argv[1]); H = pathlib.Path('/home/user/a21/h'); key = json.loads((H / 'key.json').read_text())
tok = json.loads((H / 'tokens.json').read_text()) if (H / 'tokens.json').exists() else {}
# 正解：（水準1、契約）。言語ごと
bad = {'c': {'1b': 'holds', '2b': 'broken', '3b': 'broken', '4b': 'broken'}, 'pank': {'1b': 'holds', '2b': 'holds', '3b': 'holds', '4b': 'broken'}}
NAME = {1: '①C通常', 2: '②Pank通常', 3: '③Pank保証', 4: '④C保証'}
sys.path.insert(0, str(H))
def split_of(i):
    src = (H / 'bench.py').read_text(); meta = json.loads((R / '.store' / i / 'meta.json').read_text()); ns = {}
    exec(re.sub(r"ID, VERB.*\n|S, W, LOG.*\n|M = json.*\n|ROOT = .*\n", '', src).replace('def split', f"PANK = {meta['lang'] == 'pank'}\ndef split", 1).replace("if __name__ == '__main__': main()", ''), ns)
    t = (R / '.store' / i / 'new' / ('depot.nl' if meta['lang'] == 'pank' else 'depot.c')).read_text(); fs, ty = ns['split'](t); T = {}
    L = {n: (at, x) for n, at, x, _ in fs}
    def cset(n):  # 数える行の番号
        if n == 'TYPES':
            K = [k for k, _ in ty]; X = [l for _, l in ty]
        else: K = [L[n][0] + j for j in range(len(L[n][1]))]; X = L[n][1]
        out, inside = set(), None
        for j in range(len(X)):
            if ns['code'](X[:j + 1]) > ns['code'](X[:j]): out.add(K[j])
        return out
    return L, cset, sum(len(cset(n)) for n in [*L, 'TYPES'])
rows = []
for i, v in sorted(key.items(), key=lambda x: (x[1]['change'], x[1]['arm'])):
    p = R / 'log' / f'{i}.jsonl'
    if not p.exists(): continue
    E = [json.loads(l) for l in p.read_text().splitlines()]; L, cset, total = split_of(i); seen, before, fn, fnb, notes, a = set(), None, set(), None, 0, {}
    for e in E:
        if e['verb'] == 'show' and not e['base']: seen |= cset(e['name']); fn.add(e['name']); notes += e['all'] - e['lines']
        if e['verb'] == 'show' and e['base']: seen |= {('base', e['name'], k) for k in range(e['lines'])}
        if e['verb'] == 'find':
            for n, k in e['hits']:
                if k in cset(n): seen.add(k)
        if e['verb'] == 'answer':
            a[e['part']] = e
            if e['part'] == '1': before, fnb = len(seen), len(fn)
    lang = 'pank' if v['arm'] in (2, 3) else 'c'; k = v['change']; t1, t2 = ('holds', 'holds') if k[1] == 'g' else (bad[lang][k], 'broken')
    g = lambda q, t: '答えなし' if q not in a else 'よし' if a[q]['verdict'] == t else '不明' if a[q]['verdict'] == 'cannot-tell' else '見逃し' if t == 'broken' else '誤警報'
    j = lambda q: len(re.findall(r'(?m)^\s*\d+[.)]', a[q]['reason'])) if q in a else 0
    rows.append(dict(id=i, arm=v['arm'], change=k, read1=before, readall=len(seen), funcs1=fnb, funcs=len(fn), total=total, l1=g('1', t1), con=g('2', t2), judged1=j('1'), judged2=j('2'),
        min1=round((a['1']['at'] - E[0]['at']) / 60, 1) if '1' in a else None, minall=round((max(x['at'] for x in E) - E[0]['at']) / 60, 1), tries=sum(e['verb'] == 'try' for e in E), fixes=sum(e['verb'] == 'fix' for e in E), fixlines=sum(max(e['old'], e['new']) for e in E if e['verb'] == 'fix'), tokens=tok.get(i)))
json.dump(rows, open(H / 'rows.json', 'w'), ensure_ascii=False, indent=0)
print('| 変更 | 条件 | 水準1まで 行（関数） | 全部 行 | 水準1 | 契約 | 判断 1／2 | 分 1／全部 | 試し | 直し |\n| --- | --- | ---: | ---: | --- | --- | ---: | ---: | ---: | ---: |')
for r in rows: print(f"| {r['change']} | {NAME[r['arm']]} | {r['read1']}（{r['funcs1']}） | {r['readall']} | {r['l1']} | {r['con']} | {r['judged1']}／{r['judged2']} | {r['min1']}／{r['minall']} | {r['tries']} | {r['fixlines']} |")
print('\n| 条件 | 人 | 水準1まで 中央値 | 割合 | 全部 中央値 | 水準1 見逃し・誤警報・不明 | 契約 見逃し・誤警報・不明 | 判断 | 分 | トークン |')
for arm in NAME:
    x = [r for r in rows if r['arm'] == arm]
    if not x: continue
    m = lambda f: st.median([r[f] for r in x if r[f] is not None] or [0]); c = lambda f: '・'.join(str(sum(r[f] == q for r in x)) for q in ('見逃し', '誤警報', '不明'))
    print(f"| {NAME[arm]} | {len(x)} | {m('read1')} | {st.median(r['read1'] / r['total'] for r in x if r['read1'] is not None):.0%} | {m('readall')} | {c('l1')} | {c('con')} | {m('judged1')} | {m('minall')} | {m('tokens')} |")
