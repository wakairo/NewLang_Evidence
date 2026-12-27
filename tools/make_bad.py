"""Each bad program is one good program with one mistake. (id, base, kind, repeated, what, [(old, new)])"""
import os, hashlib
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
O, Z, V, D, L, U, S = "範囲の外", "0割り", "桁あふれ", "二重の解放", "漏れ", "終わった後の使用", "入替えた後の古い範囲や長さ"
B = [
("B01","S01",O,0,"measure の添字の条件を <= にした。i が len(text) の時に element が範囲の外",[("if (i < len(text)) {\n            if (is_space","if (i <= len(text)) {\n            if (is_space")]),
("B02","S02",O,0,"is_palindrome が最後の字でなく hi 番目を読む。hi は len(text) になる",[("read(element(text, last))","read(element(text, hi))")]),
("B03","S03",O,1,"replace_all が残りでなく out 全体の長さと比べる。subspan(out, used, len(to)) が範囲の外",[("if (len(to) <= room) {","if (len(to) <= len(out)) {")]),
("B04","S05",Z,1,"count_digits が base の0を除かない。value / base が0割り",[("if (base < u32(2)) {","if (base > u32(36)) {")]),
("B05","L04",U,1,"outcome が out を解放した後に貸し出して使う",[("            let result = loan_write(out) { |w| compact(text, array_span(w)) };\n            release_heap(out);\n            match result {\n                Ok(reader) => { usize(0) },","            release_heap(out);\n            let result = loan_write(out) { |w| compact(text, array_span(w)) };\n            match result {\n                Ok(reader) => { usize(0) },")]),
("B06","S09",O,1,"cross_out の境目を <= にした。n + step が len(composite) に等しい時に store が範囲の外",[("n < len(composite) - step","n <= len(composite) - step")]),
("B07","S10",Z,0,"split が重みの合計0を除かない。/ total が0割り",[("if (total == u64(0) || len(weights) != len(shares)) {","if (len(weights) != len(shares)) {")]),
("B08","S14",Z,0,"count_bins が幅0を除かない。offset / i64(width) が0割り",[("if (width == u32(0)) {","if (width == u32(1)) {")]),
("B09","S13",V,0,"days_between の大小が逆。y - x が0より小さい",[("if (x < y) { y - x }","if (x > y) { y - x }")]),
("B10","S08",V,1,"lcm の掛け算を u32 のまま行う。a / g * b が u32 を超える",[("u64(a / g) * u64(b)","u64(a / g * b)")]),
("B11","S16",O,1,"free_place が端で先頭へ戻らない。at が len(table) に達して element が範囲の外",[("continue({ at + usize(1) } % size, tried + usize(1));\n        } else {\n            break Option<usize>::Some(at);","continue(at + usize(1), tried + usize(1));\n        } else {\n            break Option<usize>::Some(at);")]),
("B12","S17",V,1,"neighbours が ny の0を除かない。ny - 1 が0より小さい",[("nx == usize(0) || ny == usize(0)","nx == usize(0)")]),
("B13","S18",O,1,"best_value が1つ少なく確保する。read(element(table, capacity)) が範囲の外",[("try_heap_array<u32>(capacity + usize(1))","try_heap_array<u32>(capacity)")]),
("B14","S18",V,1,"consider の条件を >= にした。left と重さが等しい時に room - item@weight が0より小さい",[("if (left > item@weight) {","if (left >= item@weight && left > usize(0)) {")]),
("B15","S20",O,1,"quicksort の右側の個数が1つ多い。subspan が範囲の外",[("len(values) - middle - usize(1)));","len(values) - middle));")]),
("B16","L01",D,0,"run_ledger が page を二度閉じる",[("            close_page(page);\n            if (outcome == i32(0)) {","            close_page(page);\n            close_page(page);\n            if (outcome == i32(0)) {")]),
("B17","S22",V,1,"pop が空を除かない。used - 1 が0より小さい",[("if (used == usize(0) || used > len(jobs)) {","if (used > len(jobs)) {")]),
("B18","S23",O,1,"lower_bound の上端が1つ多い。mid が len(values) になり element が範囲の外",[("fn lower_bound(values: span<read,u32>, x: u32) -> usize {\n    loop (lo = usize(0), hi = len(values)) {","fn lower_bound(values: span<read,u32>, x: u32) -> usize {\n    loop (lo = usize(0), hi = len(values) + usize(1)) {")]),
("B19","S24",O,0,"encode が検査和に4バイトの範囲を取る。16バイトの記録の14から4つは範囲の外",[("subspan(record, usize(14), usize(2))","subspan(record, usize(14), usize(4))")]),
("B20","S25",V,1,"recent の引き算が逆。steps > next の時に next - steps が0より小さい",[("{ steps - next }","{ next - steps }")]),
("B21","S16",D,0,"main が table を二度解放する",[("            release_heap(table);\n","            release_heap(table);\n            release_heap(table);\n")]),
("B22","S22",L,0,"close が jobs を解放しない",[("    release_heap(jobs)\n","    unit\n")]),
("B23","S31",L,1,"open_buffers が二つ目の確保に失敗した時に input を返さない",[("        None => {\n            release_heap(input);\n            return Option<Buffers>::None;","        None => {\n            return Option<Buffers>::None;")]),
("B24","S31",D,1,"open_buffers が三つ目の確保に失敗した時に input を二度解放する",[("            release_heap(input);\n            release_heap(output);\n            Option","            release_heap(input);\n            release_heap(output);\n            release_heap(input);\n            Option")]),
("B25","S32",L,1,"deliver があきらめる時に data を解放しない",[("                release_heap(data);\n                usize(0)","                usize(0)")]),
("B26","S32",U,1,"send が data を解放した後に長さを読む",[("    let size = loan_read(data) { |r| len(array_span(r)) };\n    release_heap(data);","    release_heap(data);\n    let size = loan_read(data) { |r| len(array_span(r)) };")]),
("B27","S29",S,1,"push が伸ばす前の範囲 data に、伸ばした後で書く",[("    if (used == len(array_span(v@data))) {","    let data = array_span(v@data);\n    if (used == len(data)) {"),("    } else { };\n    let data = array_span(v@data);\n    if (used < len(data)) {","    } else { };\n    if (used <= len(data)) {")]),
("B28","S30",S,1,"append が伸ばす前の範囲 data に、伸ばした後で写す",[("    if (!reserve(t, len(piece))) {","    let data = array_span(t@data);\n    if (!reserve(t, len(piece))) {"),("    } else { };\n    let data = array_span(t@data);\n    let used = read(t@used);\n    if (used <= len(data) && len","    } else { };\n    let used = read(t@used);\n    if (used <= len(data) && len")]),
("B29","L06",S,1,"splice が伸ばす前の本文の範囲を、伸ばした後で使う",[("    if (!grow_text(d, after)) {","    let text = array_span(d@text);\n    if (!grow_text(d, after)) {"),("    let text = array_span(d@text);\n    if (size > len(text) || after","    if (size > len(text) || after")]),
("B30","S29",S,1,"grow が入替えた後の新しい長さで、古い持ち主の要素を読む",[("            release_heap(replace(v@data, bigger));\n","            let old = replace(v@data, bigger);\n            let size_now = len(array_span(v@data));\n            let last = loan_read(old) { |r| read(element(array_span(r), size_now - usize(1))) };\n            release_heap(old);\n")]),
("B31","S26",U,0,"destroy で終えた account を、もう一度借りて読む",[("            finalize_domain(life);","            let late = loan_read(life) { |stable| read(ref_from_ptr(read, account, stable)) };\n            finalize_domain(life);")]),
("B32","S26",L,0,"life を終えないまま出る",[("            finalize_domain(life);\n","")]),
("B33","S27",D,0,"b を二度 destroy する",[("destroy(a, ending)","destroy(b, ending)")]),
("B34","S27",L,0,"二つ目の確保に失敗した時に、一つ目を返さない",[("                    let OneBacking { allocation, raw } = first;\n                    deallocate(allocation, raw)\n","                    unit\n")]),
("B35","S28",O,0,"8バイトの領域の8番目を読む",[("storage_read_byte(s, usize(5))","storage_read_byte(s, usize(8))")]),
("B36","L02",V,1,"checked_multiply の a の上限が大きい。90億 * 30億 が i64 を超える",[("a <= i64(3000000000) &&","a <= i64(9000000000) &&")]),
("B37","L02",Z,1,"combine が除数でなく被除数の0を調べる。b が0の時に0割り",[("        if (b == i64(0)) {","        if (a == i64(0)) {")]),
("B38","L04",O,1,"string_size の終わりの条件が1つ遅い。i が len(text) の時に element が範囲の外",[("        if (i >= len(text)) {\n            break Option<usize>::None;","        if (i > len(text)) {\n            break Option<usize>::None;")]),
("B39","L05",V,1,"add_money が大きすぎる change を除かない。balance + change が i64 を超える",[("if (change < i64(-1000000000000) || change > i64(1000000000000)) {","if (change < i64(-1000000000000)) {")]),
("B40","L03",L,0,"open_report が二つ目の確保に失敗した時に group_table を返さない",[("                None => {\n                    release_heap(group_table);\n                    Option<Report>::None","                None => {\n                    Option<Report>::None")]),
]
if __name__ == "__main__":
    rows = ["# 悪い例40本", "", "行は悪い例の file の行番号。「繰返し」は、誤りのある関数を同じプログラムの中で何度も呼ぶ物。", "", "| 番号 | 元 | 種類 | 繰返し | 行 | どの操作が悪いか |", "| --- | --- | --- | --- | ---: | --- |"]
    for i, b, k, rep, why, edits in B:
        s = open(f"{R}/good/{b}.pank").read(); line = None
        for old, new in edits:
            assert s.count(old) == 1, (i, s.count(old), old)
            at = s.index(old); s = s.replace(old, new)
            n = 0
            for x, y in zip(old.split("\n"), new.split("\n")):
                if x != y: break
                n += 1
            line = s[:at].count("\n") + 1 + n
        open(f"{R}/bad/{i}.pank", "w").write(s)
        rows.append(f"| {i} | {b} | {k} | {'○' if rep else ''} | {line} | {why} |")
    rows += ["", f"繰返し：{sum(x[3] for x in B)}本。"]
    open(f"{R}/BAD.md", "w").write("\n".join(rows) + "\n")
