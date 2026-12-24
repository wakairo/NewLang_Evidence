"""Fも読む2割を選ぶ。python3 -I pick20.py 種（対象の一覧をcommitしたSHAの先頭8桁） DIR"""
import pathlib, random, sys
s, D = sys.argv[1], pathlib.Path(sys.argv[2]); r = random.Random(int(s, 16)); ids = lambda f: [l.split('\t')[0] for l in (D / f).read_text().splitlines()[1:]]
print('種', s); print('関数', *sorted(r.sample(ids('functions.tsv'), 40))); print('不具合', *sorted(r.sample(ids('vulns.tsv'), 18)))
