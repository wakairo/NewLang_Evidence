"""採点。python3 -I score.py items.json answers.jsonl OUT.tsv
answers.jsonl の1行：{"item","language","stage","repeat","answer":{…}|null,"input_tokens","output_tokens","seconds","files_read","tool_calls","rejected"}
answer が null は「答えなし」（拒否、途中で切れた、形が違う）。見逃しにも誤警報にも入れず、別に数える。人の読みは入れない。"""
import collections, itertools, json, pathlib, random, statistics, sys


def grade(theme, item, answer, language, stage, rejected):
    """1回の答えを点にする"""
    errors = answer["errors"]
    hit = [] if item["correct"] else [e for e in errors if e["function"] in item["functions"] and e["kind"] in item["kinds"]]
    near = [] if item["correct"] or hit else [e for e in errors if e["function"] in item["functions"] or e["kind"] in item["kinds"]]
    # 同じ誤りを2つの種類で書いたものは、誤警報に数えない
    false = [e for e in errors if e not in hit and e not in near]
    want = {tuple(x) for x in theme["contract"]}
    got = {(c["function"], c["kind"]) for c in answer["contract_changes"]}
    memory = set() if language == "pank" and stage == 2 and not rejected else set(theme["memory_reread_c"])
    return {
        "missed": None if item["correct"] else int(not hit), "near": len(near), "false_alarms": len(false),
        "wrong_decision": int(answer["decision"] != ("merge" if item["correct"] else "stop")),
        "contract_missed": len(want - got), "contract_extra": len(got - want),
        "behavior_missed": len(set(theme["reread"]) - set(answer["reread_for_behavior"])), "behavior_extra": len(set(answer["reread_for_behavior"]) - set(theme["reread"])),
        "memory_missed": len(memory - set(answer["reread_for_memory"])), "memory_extra": len(set(answer["reread_for_memory"]) - memory),
    }


def interval(themes, seed=2496):
    """題材ごとの差（C − Pank）の一覧の束。平均、題材を引き直した95%の幅、題材ごとに符号を入れ替える検定（全通り）の両側p。
    同じ題材の項目は似るので、項目や回を独立とは数えない。繰返しは項目の中で平均済み"""
    r = random.Random(seed)
    mean = lambda ts: statistics.fmean(x for t in ts for x in t)
    draws = sorted(mean(r.choices(themes, k=len(themes))) for _ in range(4000))
    sums = [sum(t) for t in themes]
    flips = [abs(sum(s * x for s, x in zip(signs, sums))) >= abs(sum(sums)) - 1e-9 for signs in itertools.product((1, -1), repeat=len(sums))]
    return mean(themes), draws[100], draws[3899], sum(flips) / len(flips)


def main(items_path, answers_path, out_path):
    themes = json.loads(pathlib.Path(items_path).read_text())
    where = {i["id"]: (t, i) for t in themes.values() for i in t["items"]}
    runs = [json.loads(x) for x in pathlib.Path(answers_path).read_text().splitlines()]
    cells, empty, cost = collections.defaultdict(list), collections.Counter(), collections.defaultdict(list)
    for r in runs:
        key = (r["stage"], r["language"])
        for f in ("input_tokens", "output_tokens", "seconds", "files_read", "tool_calls"):
            cost[key + (f,)].append(r[f])
        if r["answer"] is None:
            empty[key] += 1
            continue
        theme, item = where[r["item"]]
        for name, value in grade(theme, item, r["answer"], r["language"], r["stage"], r["rejected"]).items():
            if value is not None:
                group = "正しい変更" if item["correct"] else f"重大度{item['severity']}"
                cells[r["stage"], group, name, r["item"], r["language"]].append(value)
    lines = ["段階\t項目の組\t指標\tC\tPank\t差（C−Pank）\t題材を単位にした95%の幅\t検定のp\t項目数\t題材ごとの差"]
    for stage, group, name in sorted({k[:3] for k in cells}):
        ids = sorted({k[3] for k in cells if k[:3] == (stage, group, name)})
        both = [(i.split("-")[0], statistics.fmean(cells[stage, group, name, i, "c"]), statistics.fmean(cells[stage, group, name, i, "pank"])) for i in ids if cells.get((stage, group, name, i, "c")) and cells.get((stage, group, name, i, "pank"))]
        if both:
            by_theme = collections.defaultdict(list)
            for t, c, p in both:
                by_theme[t].append(c - p)
            mean, low, high, p_value = interval(list(by_theme.values()))
            each = " ".join(f"{t}:{statistics.fmean(d):+.2f}" for t, d in by_theme.items())
            lines.append(f"{stage}\t{group}\t{name}\t{statistics.fmean(c for _, c, _ in both):.2f}\t{statistics.fmean(p for *_, p in both):.2f}\t{mean:+.2f}\t{low:+.2f}〜{high:+.2f}\t{p_value:.3f}\t{len(both)}\t{each}")
    for (stage, language, f), v in sorted(cost.items()):
        lines.append(f"{stage}\t費用\t{f}（中央値）\t{language}\t{statistics.median(v):.0f}\t合計{sum(v):.0f}\t\t{len(v)}回")
    for (stage, language), n in sorted(empty.items()):
        lines.append(f"{stage}\t答えなし\t\t{language}\t{n}\t\t\t")
    pathlib.Path(out_path).write_text("\n".join(lines) + "\n")
    return lines


if __name__ == "__main__":
    print("\n".join(main(*sys.argv[1:4])))
