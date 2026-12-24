"""採点の確かめ。作り物の答えで、正解・見逃し・場所違い・誤警報・答えなしが正しく数えられるか。python3 selftest.py"""
import json, pathlib, sys, tempfile

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import score
from items import THEMES as T

perfect = lambda t, i, lang, stage: {
    "contract_changes": [{"function": f, "kind": k} for f, k in t["contract"]], "reread_for_behavior": t["reread"],
    "reread_for_memory": [] if lang == "pank" and stage == 2 else t["memory_reread_c"],
    "errors": [] if i["correct"] else [{"function": i["functions"][0], "kind": k, "when": ""} for k in i["kinds"]], "decision": "merge" if i["correct"] else "stop"}
for t in T.values():
    assert len(t["items"]) == 5 and set(t["reread"]) <= set(t["functions"])
    for i in t["items"]:
        for lang in ("c", "pank"):
            for stage in (1, 2):
                g = score.grade(t, i, perfect(t, i, lang, stage), lang, stage, False)
                assert not any(g.values()), (i["id"], g)
        if not i["correct"]:
            assert set(i["functions"]) <= set(t["functions"])
            a = perfect(t, i, "c", 1)
            g = score.grade(t, i, a | {"errors": [], "decision": "merge"}, "c", 1, False)
            assert g["missed"] == g["wrong_decision"] == 1 and g["false_alarms"] == 0
            g = score.grade(t, i, a | {"errors": [{"function": "無い関数", "kind": i["kinds"][0], "when": ""}]}, "c", 1, False)
            assert g["missed"] == 1 and g["near"] == 1 and g["false_alarms"] == 0
        g = score.grade(t, i, perfect(t, i, "c", 1) | {"errors": [{"function": "無い関数", "kind": "other", "when": ""}]}, "c", 1, False)
        assert g["false_alarms"] == 1
with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d)
    rows = []
    for t in T.values():
        for i in t["items"]:
            for lang in ("c", "pank"):
                a = perfect(t, i, lang, 2)
                if lang == "c" and not i["correct"] and i["severity"] == 1:
                    a |= {"errors": []}  # C だけが重大度1を全部見逃す
                rows.append({"item": i["id"], "language": lang, "stage": 2, "repeat": 0, "answer": a, "input_tokens": 1, "output_tokens": 1, "seconds": 1, "files_read": 1, "tool_calls": 1, "rejected": False})
    rows.append(rows[0] | {"answer": None})
    (d / "i").write_text(json.dumps(T)), (d / "a").write_text("\n".join(map(json.dumps, rows)))
    out = score.main(d / "i", d / "a", d / "o")
    row = next(x for x in out if x.startswith("2\t重大度1\tmissed")).split("\t")
    assert row[3:6] == ["1.00", "0.00", "+1.00"] and row[7] == str(sum(not i["correct"] and i["severity"] == 1 for t in T.values() for i in t["items"])), row
    assert any("答えなし" in x for x in out)
print("合格")
print({s: sum(not i["correct"] and i["severity"] == s for t in T.values() for i in t["items"]) for s in (1, 2)})
