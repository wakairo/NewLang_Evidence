#!/usr/bin/env python3
"""What has to be shown, under which premises, and how far it is shown: one list for the compiler's own answers and for those from elsewhere (#2677, #2704; one example, no format is fixed by it).
usage: items.py list NEWLANGC SOURCE.nl [record options]                     the items, as the compiler counts them; nothing that was asked of a solver goes into this list
       items.py match NEWLANGC SOURCE.nl ANSWERS.json [record options]       what the answers are worth for them
ANSWERS.json: [{"item", "pin", "shows": the proposition, "premises": [{"says", "from": an item, "path", "type" or "outside"}], "result": "proved" | "refuted" | other, "covers": null or the part, "by"}]
An answer is used only for the item, the version and the settings that its pin names; the pin is made of the source, the compiler, the settings and all that the row depends on."""
import json, os, subprocess, sys
TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../b/assurance.py"); KIND = {"arithmetic": "数があふれない", "stop": "assert が失敗しない", "answer": "答えが望む物である", "access": "そこに在る物だけを使う", "release": "1度だけ返す"}
def items(cc, source, more):
    """(record, {id: row}). Empty and `stopped` if the compiler refuses: it counts nothing then, and that is not the same as nothing being left."""
    r = subprocess.run([sys.executable, "-B", TOOL, "record", cc, source, *more], capture_output=True, text=True)
    if r.returncode: sys.exit("no record: " + r.stderr[-300:])
    R = json.loads(r.stdout); return R, {x["id"]: x for x in R["rows"]}
def judge(R, I, answers):
    """{item: (state, why)}; state is shown, part, refuted or open."""
    A, out = {}, {}
    for a in answers: A.setdefault(a["item"], []).append(a)
    stray = [f"{i}：この版に無い項目への答え" for i in A if i not in I]
    def one(i, seen):
        if i in out: return out[i]
        if i in seen: return "open", "自分を示すのに、自分を使っている"
        x = I[i]; before = lambda j: I[j]["function"] != x["function"] or 0 <= I[j]["index"] < x["index"] or x["index"] < 0; told = []
        if x["ground"] == "static": return "shown", "コンパイラが示した" + (f"（記録は念のため、{'、'.join(x['relies'])} が失敗しない実行だけとする）" if x["relies"] else "")
        for a in A.get(i, []):
            if a["pin"] != x["pin"]: told.append(("open", "別の版か、別の設定の答え。この項目には使えない")); continue
            if a["result"] == "refuted": told.append(("refuted", f"反例がある：{a.get('example')}")); continue
            if a["result"] != "proved": told.append(("open", f"{a['by']} は示せなかった：{a['result']}")); continue
            bad = []
            for p in a["premises"]:
                f = p["from"]
                if "".join(p["says"].split()) == "".join(a["shows"].split()): bad.append(f"示したい条件「{p['says']}」そのものを仮定している")
                elif f == "outside": bad.append(f"「{p['says']}」は、外から置いた仮定で、誰も示していない")
                elif f in I:
                    if not before(f): bad.append(f"「{p['says']}」は、後で確かめる {f} の条件で、ここではまだ使えない")
                    else: s, w = one(f, (*seen, i)); bad += [] if s == "shown" else [f"頼る {f} が、まだ示されていない"]
                elif f not in ("path", "type"): bad.append(f"「{p['says']}」の出所「{f}」が分からない")
            told.append(("open", "。".join(bad)) if bad else ("part", f"{a['by']} が示したのは {a['covers']} だけ") if a.get("covers") else ("shown", f"{a['by']} が「{a['shows']}」を示した。前提：{'、'.join(p['says'] + '（' + p['from'] + '）' for p in a['premises']) or '無い'}"))
        if {"refuted", "shown"} <= {t[0] for t in told}: told = [("refuted", w + "。成り立つという答えもある。どちらかが間違っているので、調べる") for s, w in told if s == "refuted"]
        out[i] = next((t for s in ("refuted", "shown", "part", "open") for t in told if t[0] == s), ("open", "誰も聞いていない")); return out[i]
    return {i: one(i, ()) for i in I if I[i]["guarantee"] in ("arithmetic", "stop")}, stray
if __name__ == "__main__":
    what, cc, source, *more = sys.argv[1:]; A = json.load(open(more.pop(0))) if what == "match" else []; R, I = items(os.path.abspath(cc), source, more); text = open(source).read().encode()
    print(f"版 {R['source'][:12]}、コンパイラ {R['compiler'][:12]}、設定 --contracts={R['contracts']}。usize の幅は、記録に無い"); J, stray = judge(R, I, A)
    for i, (s, w) in sorted(J.items(), key=lambda k: (I[k[0]]["function"], I[k[0]]["index"])):
        x = I[i]; print(f"{i}　{x['at']}「{x['operation']}」{KIND[x['guarantee']]}　pin {x['pin'][:12]}\n    " + dict(shown="確かめた", part="一部だけ確かめた", refuted="破れている", open="まだ").get(s) + "：" + w)
    for x in stray: print(x)
    left = [i for i, (s, _) in J.items() if s != "shown"]; print("列挙はここで止まった：コンパイラがこの版を断ったので、残りがいくつかは分からない" if not R["accepted"] else f"列挙は最後まで。数の操作と assert の項目 {len(J)}、残り {len(left)}" + (f"（{'、'.join(left)}）" if left else "")); sys.exit(0 if R["accepted"] and not left else 1)
