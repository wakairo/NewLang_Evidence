"""report.py CANDIDATE: Markdown tables and the refused programs, from results/CANDIDATE."""
import sys, json, re, os
c = sys.argv[1]; d = f"results/{c}/good"; g = json.load(open(d + "/results.json"))
rec = "L01 L02 L03 L04 S07 S08 S11 S20 S21 S32".split()
print("<details><summary>良い例40本：判定、時間、最大メモリ</summary>\n\n| 番号 | 再帰 | 通った | 検査だけ 秒 | MB | Cまで 秒 | MB | 確保／解放 |\n| --- | --- | --- | ---: | ---: | ---: | ---: | --- |")
for x in g:
    ok = x.get("passed"); print(f"| {x['id']} | {'○' if x['id'] in rec else ''} | {'○' if ok else '拒否'} | {x['check_s']:.3f} | {x['check_mb']} | " + (f"{x['emit_s']:.3f} | {x['emit_mb']} | {x['allocs']}／{x['frees']} |" if ok else "– | – | – |"))
print("\n</details>\n\n<details><summary>拒否された良い例の診断とソース（そのまま。診断は <code>--errors=some</code> 、ソースは診断が指す関数の全体）</summary>\n")
for x in g:
    if x["check"] == 0: continue
    n = x["id"]; t = open(f"{d}/diag/{n}.all.txt").read().strip(); src = open(f"good/{n}.pank").read().split("\n")
    print(f"**{n}**\n\n```text\n{t}\n```\n"); seen = set()
    for m in re.finditer(r"^\S+?:(\d+):\d+-\S+ error", t, re.M):
        i = int(m[1]) - 1
        while not re.match(r"(export\(c\) )?fn ", src[i]): i -= 1
        if i in seen: continue
        seen.add(i); j = i
        while src[j] != "}": j += 1
        print(f"{i+1}行目から\n\n```text\n" + "\n".join(src[i:j+1]) + "\n```\n")
print("</details>")
