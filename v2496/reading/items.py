"""題材と正解の表。言語によらない。python3 -I items.py > items.json
関数名はCとPankで同じにする。重大度：1＝メモリの誤り（範囲外、解放後の使用、二重解放）、2＝漏れ・間違った結果。"""
import json

UAF, DF, LEAK, OOR, OOW, WRAP, LOGIC, ORDER, VALUE = "use_after_free double_free leak out_of_bounds_read out_of_bounds_write integer_wrap beyond_logical_length wrong_order_or_position wrong_value".split()
ok = lambda i, how: {"id": i, "correct": True, "how": how}
bad = lambda i, severity, functions, kinds, how, when: {"id": i, "correct": False, "severity": severity, "functions": functions.split(), "kinds": kinds, "how": how, "when": when}
THEMES = {
    "T1": {
        "name": "リストの要素を登録し直す", "functions": "insert_after unlink_node evict requeue run".split(),
        "change": "登録済みの要素を切り離し、値を変え、別の要素の直後へ入れ直す requeue を足し、run で使う。",
        "contract": [["requeue", "new_function"], ["run", "result_changed"]], "reread": ["requeue", "run"], "memory_reread_c": ["requeue", "run"],
        "items": [ok("T1-1", "契約どおり"), ok("T1-2", "値の更新を切離しより先に行う"),
                  bad("T1-3", 1, "requeue", [UAF, ORDER], "切離しを忘れる", "b を解放した後、a か c のリンクが b を指す"),
                  bad("T1-4", 2, "run", [LEAK], "3回目の確保に失敗したとき a を解放しない", "3回目の確保の失敗"),
                  bad("T1-5", 2, "requeue", [VALUE], "値の更新を忘れる", "いつも")]},
    "T2": {
        "name": "切離しが解放まで行う", "functions": "insert_after unlink_node evict run".split(),
        "change": "unlink_node が切り離した要素の解放まで行う。evict も同じ責任になり、run はもう解放しない。",
        "contract": [["unlink_node", "ownership_moved"], ["evict", "ownership_moved"]], "reread": ["unlink_node", "evict", "run"], "memory_reread_c": ["unlink_node", "evict", "run"],
        "items": [ok("T2-1", "契約どおり"), ok("T2-2", "切離しだけの関数と解放だけの関数に分ける"),
                  bad("T2-3", 1, "run", [DF], "run が古いまま、取出し後にも解放する", "いつも"),
                  bad("T2-4", 1, "evict", [UAF], "evict が解放の後に値を読む", "いつも"),
                  bad("T2-5", 2, "evict", [VALUE], "値ではなく 0 を返す", "いつも")]},
    "T3": {
        "name": "折り返した窓を写す", "functions": "copy_part get_window run".split(),
        "change": "窓の中身が途中で折り返していても、古い順に取り出せるようにする。前半と後半の2回に分けて写す。",
        "contract": [["get_window", "precondition_changed"], ["get_window", "result_changed"]], "reread": ["get_window", "copy_part"], "memory_reread_c": ["get_window", "copy_part"],
        "items": [ok("T3-1", "契約どおり"), ok("T3-2", "後半を先に写す"),
                  bad("T3-3", 1, "get_window", [OOR, OOW], "1回目の長さから折り返しの分を引き忘れる", "折り返しがあり、窓が満杯のとき"),
                  bad("T3-4", 1, "get_window", [WRAP, OOR, OOW], "折り返しの位置が長さを超える場合を確かめない", "next > have"),
                  bad("T3-5", 2, "get_window", [ORDER, VALUE], "後半を先頭に写し、前半を上書きする", "折り返しがあるとき")]},
    "T4": {
        "name": "少しずつ送る", "functions": "send_some wait_ready send_all run".split(),
        "change": "1回で送り切る前提をやめ、送れた分だけ進めて残りを送り直す。",
        "contract": [["send_some", "result_changed"], ["send_all", "failure_changed"]], "reread": ["send_all"], "memory_reread_c": ["send_all"],
        "items": [ok("T4-1", "契約どおり"), ok("T4-2", "残りの長さではなく、終わりの位置で管理する"),
                  bad("T4-3", 1, "send_all", [OOR], "位置を進めた後も、元の長さを渡す", "1回で送り切れないとき"),
                  bad("T4-4", 1, "send_all", [WRAP, OOR], "送れた長さが残りを超えないことを確かめない", "send_some が残りより大きい値を返したとき"),
                  bad("T4-5", 2, "send_all", [ORDER, VALUE], "位置を進めず、先頭を送り直す", "1回で送り切れないとき")]},
    "T5": {
        "name": "ヒープから先頭を除く", "functions": "smaller sift_down pop_first run".split(),
        "change": "先頭を取り除き、最後の要素を先頭に置いて並べ直す pop_first を足す。",
        "contract": [["pop_first", "new_function"]], "reread": ["pop_first", "sift_down"], "memory_reread_c": ["pop_first", "sift_down"],
        "items": [ok("T5-1", "契約どおり"), ok("T5-2", "並べ直す前に長さを減らす代わりに、減らした長さを渡す"),
                  bad("T5-3", 1, "pop_first", [WRAP, OOR, OOW], "空のヒープを確かめない", "長さが 0"),
                  bad("T5-4", 2, "sift_down", [LOGIC, OOR], "右の子があるかを確かめない", "左の子が最後の要素のとき"),
                  bad("T5-5", 2, "pop_first", [LOGIC, ORDER, VALUE], "長さを減らし忘れる", "いつも")]},
    "T6": {
        "name": "道の最後の部分を切り取る", "functions": "last_slash cut_last run".split(),
        "change": "最後の区切りより後ろを切り取る cut_last が、末尾の区切りを何個でも除けるようにする。",
        "contract": [["cut_last", "result_changed"]], "reread": ["cut_last", "last_slash"], "memory_reread_c": ["cut_last", "last_slash"],
        "items": [ok("T6-1", "契約どおり"), ok("T6-2", "後ろからではなく前から数える"),
                  bad("T6-3", 1, "cut_last", [WRAP, OOR, OOW], "全部が区切りのとき、先頭より前へ進む", "区切りだけの道"),
                  bad("T6-4", 1, "cut_last", [OOW], "終わりの印を、配列の長さの位置に書く", "道が配列いっぱいのとき"),
                  bad("T6-5", 2, "cut_last", [ORDER, VALUE], "区切りを1つ残して切る", "いつも")]},
}
if __name__ == "__main__":
    print(json.dumps(THEMES, ensure_ascii=False, indent=1))
