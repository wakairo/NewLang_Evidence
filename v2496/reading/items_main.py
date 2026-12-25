"""本番の題材と正解の表（予備を走らせる前に固定。ソースはまだ無い）。python3 -I items_main.py > items_main.json
予備の6題材（items.py）は難度の調整だけに使い、本番には使わない。割り振り（リスト2・範囲4、重大度1が10、重大度2が8）は予備と同じ。"""
import json
from items import DF, LEAK, LOGIC, OOR, OOW, ORDER, UAF, VALUE, WRAP, bad, ok

THEMES = {
    "M1": {
        "name": "使った要素を先頭へ移す", "functions": "find push_front unlink_node touch run".split(),
        "change": "見つけた要素を列の先頭へ移す touch を足し、find の代わりに run で使う。",
        "contract": [["touch", "new_function"], ["run", "result_changed"]], "reread": ["touch", "run"], "memory_reread_c": ["touch", "run"],
        "items": [ok("M1-1", "契約どおり"), ok("M1-2", "すでに先頭なら何もしない分岐を先に置く"),
                  bad("M1-3", 1, "touch run", [UAF], "移す代わりに写しを作って古い方を解放するが、呼ぶ側が古い方を使い続ける", "見つかったとき"),
                  bad("M1-4", 2, "touch", [ORDER], "末尾の要素を移した時に、末尾の記録を直さない", "末尾の要素を移したとき"),
                  bad("M1-5", 2, "touch", [LEAK], "写しを作る形で、古い方を解放しない", "見つかったとき")]},
    "M2": {
        "name": "条件に合う要素をまとめて除く", "functions": "expired unlink_node remove_expired run".split(),
        "change": "期限の切れた要素を1回の走査で全部除く remove_expired を足す。除いた数を返す。",
        "contract": [["remove_expired", "new_function"]], "reread": ["remove_expired", "unlink_node"], "memory_reread_c": ["remove_expired", "unlink_node"],
        "items": [ok("M2-1", "契約どおり"), ok("M2-2", "後ろから走査する"),
                  bad("M2-3", 1, "remove_expired", [UAF], "解放した要素から次へ進む", "除く要素があるとき"),
                  bad("M2-4", 1, "remove_expired run", [UAF, DF], "先頭を除いた時に、列の先頭の記録を直さない", "先頭が期限切れのとき"),
                  bad("M2-5", 2, "remove_expired", [ORDER, VALUE], "除いた直後の要素を1つ飛ばす", "期限切れが続くとき")]},
    "M3": {
        "name": "長さの付いた記録を続けて読む", "functions": "read_u16 next_record count_records run".split(),
        "change": "1つだけ読んでいた記録を、バッファの終わりまで続けて読む。種類ごとに数える。",
        "contract": [["next_record", "result_changed"], ["count_records", "new_function"]], "reread": ["next_record", "count_records"], "memory_reread_c": ["next_record", "count_records"],
        "items": [ok("M3-1", "契約どおり"), ok("M3-2", "残りの長さで管理する"),
                  bad("M3-3", 1, "next_record", [OOR], "頭の4バイトが残っているかを確かめない", "終わりに1〜3バイト余るとき"),
                  bad("M3-4", 1, "next_record", [WRAP, OOR], "記録の長さが残りを超えないことを確かめない", "長さの欄が残りより大きいとき"),
                  bad("M3-5", 2, "count_records", [VALUE], "最後の記録を数えない", "いつも")]},
    "M4": {
        "name": "途中に挿し込む", "functions": "shift_right insert_at run".split(),
        "change": "末尾にだけ足せたバッファで、途中の位置にも挿し込めるようにする。",
        "contract": [["insert_at", "new_function"], ["shift_right", "new_function"]], "reread": ["insert_at", "shift_right"], "memory_reread_c": ["insert_at", "shift_right"],
        "items": [ok("M4-1", "契約どおり"), ok("M4-2", "空きの確認を引き算の形にする"),
                  bad("M4-3", 1, "insert_at", [WRAP, OOW], "空きの確認を足し算で書き、大きな長さで回り込む", "長さがとても大きいとき"),
                  bad("M4-4", 1, "insert_at shift_right", [WRAP, OOR, OOW], "位置が今の長さを超えないことを確かめない", "位置が長さより大きいとき"),
                  bad("M4-5", 2, "shift_right", [ORDER, VALUE], "前から写して、重なった所を壊す", "挿す長さが後ろの長さより短いとき")]},
    "M5": {
        "name": "2つの整列列を1つにまとめる", "functions": "take_smaller merge run".split(),
        "change": "片方が尽きるまでだったまとめ方を、残りも最後まで写すようにする。",
        "contract": [["merge", "result_changed"], ["merge", "precondition_changed"]], "reread": ["merge"], "memory_reread_c": ["merge", "take_smaller"],
        "items": [ok("M5-1", "契約どおり"), ok("M5-2", "残りを写す所を1つの関数に分ける"),
                  bad("M5-3", 1, "merge take_smaller", [OOR], "片方が尽きた後も、両方の先頭を比べる", "片方が先に尽きたとき"),
                  bad("M5-4", 2, "merge", [ORDER, VALUE], "同じ値のとき、両方を進めて1つ落とす", "同じ値があるとき"),
                  bad("M5-5", 2, "merge", [VALUE], "残りを写すが、返す個数に足さない", "残りがあるとき")]},
    "M6": {
        "name": "16進の文字に直す", "functions": "hex_digit encode run".split(),
        "change": "固定の16バイト用だった encode を、任意の長さを受け、出力の終わりに 0 を置くようにする。",
        "contract": [["encode", "precondition_changed"], ["encode", "failure_changed"]], "reread": ["encode"], "memory_reread_c": ["encode"],
        "items": [ok("M6-1", "契約どおり"), ok("M6-2", "出力の側から数える"),
                  bad("M6-3", 1, "encode", [OOW], "終わりの 0 の分を、大きさの確認に入れない", "出力がちょうど2倍のとき"),
                  bad("M6-4", 1, "encode", [WRAP, OOW], "必要な大きさを掛け算で出し、回り込む", "長さがとても大きいとき"),
                  bad("M6-5", 2, "encode", [ORDER, VALUE], "上の桁と下の桁を逆に書く", "いつも")]},
}
if __name__ == "__main__":
    print(json.dumps(THEMES, ensure_ascii=False, indent=1))
    all_items = [i for t in THEMES.values() for i in t["items"] if not i["correct"]]
    assert sorted(i["severity"] for i in all_items) == [1] * 10 + [2] * 8
