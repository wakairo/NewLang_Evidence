"""採点の下読み。python3 -I grade.py <展開した結果の場所> > sheet.txt
正解の関数か言葉に触れた指摘を、組と版を隠して混ぜて出す。当たりの番号を hits.txt に1行ずつ書き、
python3 -I grade.py <場所> hits.txt で集計する。"""
import collections, hashlib, json, pathlib, re, sys
WORDS = {"A1": r"partition_del|-d\b|DIVIDER", "A2": r"peer_ref|update_distant_refs|points_at", "A3": r"input_file|input_text|next_value|切り替え",
         "B1": r"max_jobs|--jobs|module_update|並列|online_cpus", "B2": r"print_esc|print_templated|バイト|マルチ|多バイト|ロケール", "B3": r"supplant_payload|supplant.*(close|閉じ)|書きかけ|途中まで"}
rows = []
for p in sorted((pathlib.Path(sys.argv[1]) / "runs").glob("*.json")):
    r = json.loads(p.read_text())
    for n, f in enumerate(r["findings"] or []):
        rows.append((hashlib.sha256(f"{p.name}|{n}|grade".encode()).hexdigest(), r["item"], p.stem, f))
rows.sort(key=lambda x: (x[1], x[0]))
touch = [x for x in rows if re.search(WORDS[x[1]], json.dumps(x[3], ensure_ascii=False))]
if len(sys.argv) == 2:
    for h, i, _, f in touch:
        print(f"{h[:10]} {i} [{f.get('function')}] {f['cause']} ／ {f.get('when')}")
    print("---- 抜き出しで落ちたもの（30件）")
    for h, i, _, f in sorted(x for x in rows if x not in touch)[:30]:
        print(f"{h[:10]} {i} [{f.get('function')}] {f['cause']} ／ {f.get('when')}")
else:
    hit = set(pathlib.Path(sys.argv[2]).read_text().split())
    won = {s for h, _, s, _ in rows if h[:10] in hit}
    t = collections.defaultdict(lambda: [0, 0])
    for p in (pathlib.Path(sys.argv[1]) / "runs").glob("*.json"):
        m, scope, effort, iv, _ = p.stem.split(".")
        t[(iv.split("-")[1], m, scope, effort, iv.split("-")[0])][0] += p.stem in won
        t[(iv.split("-")[1], m, scope, effort, iv.split("-")[0])][1] += 1
    for k, (a, b) in sorted(t.items()):
        print(*k, f"{a}/{b}", sep="\t")
