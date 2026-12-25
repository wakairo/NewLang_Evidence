"""題材をくじで選ぶ。python3 -I draw_real.py SEED VULN_JSON V_VULNS_TSV > draw_real.tsv
SEED は PLAN_REAL.md を固定した commit の先頭8桁。VULN_JSON は sha256 da480f6b… の版。
メモリの誤り：v_vulns.tsv の87件から、Pankの核をもう書いた18件（pick20.txt）を除いた69件。その他：残りの171件。先頭から調整、本番、控え。"""
import json, pathlib, random, sys

seed, raw, table = sys.argv[1], pathlib.Path(sys.argv[2]).read_text(), pathlib.Path(sys.argv[3])
used = {x for l in (table.parent / "pick20.txt").read_text().splitlines() if l.startswith("不具合") for x in l.split()[1:]}
row = {l.split("\t")[0]: l.split("\t")[1] for l in table.read_text().splitlines()[1:]}
info = {x["aliases"][0]: x for x in json.loads(raw)}
r = random.Random(seed)
print("組\t順\t使い道\tid\t公開日\t原因の行\t影響した版の数\t表題")
for group, ids, cut in (("メモリ", sorted(set(row) - used), (4, 20)), ("その他", sorted(set(info) - set(row)), (2, 10))):
    r.shuffle(ids)
    for k, i in enumerate(ids):
        x = info[i]
        print(group, k + 1, "調整" if k < cut[0] else "本番" if k < cut[1] else "控え", i, x["published"][:10], row.get(i, "—"), len(x["affected"][0]["versions"]), x["summary"], sep="\t")
