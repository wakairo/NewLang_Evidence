"""正しい例の写しに、誤りを1つだけ入れて neg/ に書く。old はちょうど1回だけ現れること。mark は、誤りの操作がある行の文字列（新しいfileの中で nth 番目）。"""
import pathlib, sys
root = pathlib.Path(sys.argv[1])
N = []
def neg(name, base, kind, edits, mark, why, nth=1):
    N.append((name, base, kind, edits, mark, why, nth))

neg('N01', 'S01', '範囲の外', [("    loop (i = start) {\n        if (i < len(text)) {", "    loop (i = start) {\n        if (i <= len(text)) {")],
    "if (is_space(read(element(text, i)))) { break i; }", "語が文の終わりまで続くと、i が len(text) と等しいまま要素を読む")
neg('N02', 'S04', '桁あふれ', [("len(field) - usize(1) - done", "len(field) - usize(2) - done")],
    "len(field) - usize(2) - done", "最後の桁では done が len(field)-1 なので、引き算が0を下回る")
neg('N03', 'S06', '桁あふれ', [("fn tail_of(text: span<read,u8>, pattern: span<read,u8>) -> bool {\n    if (len(text) == usize(0)) {", "fn tail_of(text: span<read,u8>, pattern: span<read,u8>) -> bool {\n    if (len(pattern) == usize(0)) {")],
    "matches(subspan(text, usize(1), len(text) - usize(1)), pattern)", "空の text で、len(text) - 1 が0を下回る")
neg('N04', 'S07', '0割り', [("if (b == u64(0)) { a } else", "if (a == u64(0)) { b } else")],
    "gcd(b, a % b)", "再帰の最後に b が0になり、a % b が0で割る")
neg('N05', 'S08', '漏れ', [("                release_heap(flags);\n", "")],
    "Option<PrimeReport>::Some(r)", "Some の腕の出口で、flags が解放されずに残る")
neg('N06', 'S12', '二重の解放', [("            release_heap(cells);\n", "            release_heap(cells);\n            release_heap(cells);\n")],
    "release_heap(cells);", "解放した cells をもう一度解放する", 2)
neg('N07', 'S13', '終わった後の使用', [("            end_table(table)\n", "            end_table(table);\n            let late = loan_read(table) { |r| get_or(r, u32(7), u32(0)) };\n            assert(late == u32(101))\n")],
    "let late = loan_read(table)", "end_table が消費した table を、もう一度借りて読む")
neg('N08', 'S17', '範囲の外', [("len(items) - middle - usize(1)))", "len(items) - middle))")],
    "sort(subspan(items, middle + usize(1), len(items) - middle))", "右側の個数が1つ多く、終わりを1つ越える")
neg('N09', 'S17', '範囲の外', [("let last = len(items) - usize(1);", "let last = len(items);")],
    "swap(element(items, len(items) / usize(2)), element(items, last));", "last が len(items) と等しく、要素の外を指す")
neg('N10', 'S18', '範囲の外', [("if (at < len(heap) / usize(2)) {", "if (at <= len(heap) / usize(2)) {")],
    "if (read(element(heap, at)) < read(element(heap, larger))) {", "子の無い節で、left が len(heap) 以上になる")
neg('N11', 'S19', '桁あふれ', [("                        k - bands@not_larger\n", "                        k - bands@not_larger - usize(2)\n")],
    "k - bands@not_larger - usize(2)", "k と not_larger の差が2に満たない時（k=2 で not_larger=1）、引き算が0を下回る")
neg('N12', 'S22', '範囲の外', [("store(element(columns, row), column);", "store(element(columns, row + column), column);")],
    "store(element(columns, row + column), column);", "row + column が盤の大きさ以上になる")
neg('N13', 'S23', '桁あふれ', [("if (item@weight <= room) {", "if (room <= item@weight) {")],
    "read(element(best, room - item@weight))", "上限2で重さ5の品を調べる時、room - weight が0を下回る")
neg('N14', 'S28', '二重の解放', [("            release_heap(input);\n            Setup::NoOutput", "            release_heap(input);\n            release_heap(input);\n            Setup::NoOutput")],
    "            release_heap(input);", "NoOutput の腕で input を2回解放する", 3)
neg('N15', 'S27', '終わった後の使用', [("                        let node = ref_from_ptr(read, head, stable);\n                        match read(node@next) {\n                            None => { true },", "                        let node = ref_from_ptr(read, tail, stable);\n                        match read(node@next) {\n                            None => { true },")],
    "let node = ref_from_ptr(read, tail, stable);", "destroy で終わり、領域も返した節を、もう一度借りる")
neg('N16', 'S29', '二重の解放', [("                            unpack(last);\n", "                            unpack(last);\n                            unpack(last);\n")],
    "                            unpack(last);", "消費した荷物 last をもう一度渡して解放する", 2)
neg('N17', 'S29', '漏れ', [("                            unpack(last);\n", "")],
    "Refused(last) => {", "3回断られた荷物 last が、解放されずに腕の出口に残る")
neg('N18', 'S30', '入替えの後の古い範囲', [("    let size = capacity(list);\n    let ready", "    let cells = array_span(list@data);\n    let size = len(cells);\n    let ready"), ("    if (ready) {\n        let cells = array_span(list@data);\n", "    if (ready) {\n")],
    "resize(list, usize(4))", "広げる前の範囲 cells を持ったまま持ち主を入れ替え、後で cells に書く。使う行は store(element(cells, used), value)")
neg('N19', 'S30', '入替えの後の古い長さ', [("            let tight = loan_read(list)", "            let stale = loan_read(list) { |r| read(element(array_span(r@data), size - usize(1))) };\n            let tight = loan_read(list)")],
    "let stale = loan_read(list)", "縮める前の長さ size（32）で、縮めた後の範囲（18）を読む")
neg('N20', 'S31', '入替えの後の古い範囲', [("    let count = len(bytes);\n", "    let count = len(bytes);\n    let cells = array_span(text@data);\n"), ("        let used = read(text@used);\n        let cells = array_span(text@data);\n        if (used <= len(cells) && count", "        let used = read(text@used);\n        if (used <= len(cells) && count")],
    "if (make_room(text, count)) {", "広げる前の範囲 cells を持ったまま make_room が持ち主を入れ替え、後で cells に写す。使う行は copy_elements(subspan(cells, used, count), bytes)")
neg('N21', 'S32', '入替えの後の古い範囲', [("    let full = depth >= len(array_span(stack@items));\n", "    let items = array_span(stack@items);\n    let full = depth >= len(items);\n"), ("    } else { };\n    let items = array_span(stack@items);\n    if (depth < len(items)) {", "    } else { };\n    if (depth < len(items)) {")],
    "if (full && !widen(stack)) {", "広げる前の範囲 items を持ったまま widen が持ち主を入れ替える。使う行は store(element(items, depth), item)")
neg('N22', 'S32', '漏れ', [("            release_heap(last_items);\n", "")],
    "let Stack { items: last_items, depth } = stack;", "分解で得た last_items が、解放されずに出口に残る")
neg('N23', 'S33', '二重の解放', [("            release_heap(last_nodes)\n", "            release_heap(last_nodes);\n            release_heap(last_nodes)\n")],
    "release_heap(last_nodes)", "解放した last_nodes をもう一度解放する", 2)
neg('N24', 'S33', '終わった後の使用', [("            release_heap(last_nodes)\n", "            release_heap(last_nodes);\n            let late = loan_read(tree) { |r| height(array_span(r@nodes), usize(1)) };\n            assert(late == u32(4))\n")],
    "let late = loan_read(tree)", "分解して解放した tree を、もう一度借りて読む")
neg('N25', 'L02', '0割り', [("fn divide(kind: u8, a: i64, b: i64, at: usize) -> Eval {\n    if (b == i64(0)) {", "fn divide(kind: u8, a: i64, b: i64, at: usize) -> Eval {\n    if (a == i64(0)) {")],
    "Eval::Value(a / b)", "除数でなく被除数を確かめているので、1 / 0 で0割りになる。同じ理由で、上の a % b の行も誤り")
neg('N26', 'L02', '桁あふれ', [("if (a <= i64(9223372036854775807) - b) { Option<i64>::Some(a + b) }", "if (a <= i64(9223372036854775807)) { Option<i64>::Some(a + b) }")],
    "if (a <= i64(9223372036854775807)) { Option<i64>::Some(a + b) }", "b を引かずに比べているので、a + b が i64 を越える")
neg('N27', 'L02', '漏れ', [("    end_machine(machine);\n", "")],
    "    fault@code", "run_script の出口で、machine が解放されずに残る")
neg('N28', 'L02', '入替えの後の古い範囲', [("    let room = count < len(array_span(parser@nodes));\n", "    let nodes = array_span(parser@nodes);\n    let room = count < len(nodes);\n"), ("    if (room || grow_nodes(parser)) {\n        let nodes = array_span(parser@nodes);\n", "    if (room || grow_nodes(parser)) {\n")],
    "if (room || grow_nodes(parser)) {", "広げる前の範囲 nodes を持ったまま grow_nodes が持ち主を入れ替える。使う行は store(element(nodes, count), node)")
neg('N29', 'L05', '範囲の外', [("let rest = len(items) - half;", "let rest = half + usize(1);")],
    "merge_sort(subspan(items, half, rest), subspan(scratch, half, rest));", "個数が偶数の時、half + rest が len(items) を1つ越える")
neg('N30', 'L05', '漏れ', [("            release_heap(scratch);\n", "")],
    "loan_write(scratch) { |w| merge_sort(", "作業用の scratch が、解放されずに腕の出口に残る")
neg('N31', 'L05', '入替えの後の古い範囲', [("    let has_room = used < len(array_span(book@entries)) || grow(book);\n", "    let entries = array_span(book@entries);\n    let has_room = used < len(entries) || grow(book);\n"), ("    if (has_room) {\n        let entries = array_span(book@entries);\n", "    if (has_room) {\n")],
    "let has_room = used < len(entries) || grow(book);", "広げる前の範囲 entries を持ったまま grow が持ち主を入れ替える。使う行は store(element(entries, used), booking)")
neg('N32', 'L01', '桁あふれ', [("let shift = { usize(7) - i } * usize(8);", "let shift = { usize(6) - i } * usize(8);")],
    "let shift = { usize(6) - i } * usize(8);", "i が7の時、6 - i が0を下回る")
neg('N33', 'L01', '入替えの後の古い範囲', [("    let full = count >= len(array_span(ledger@items));\n", "    let items = array_span(ledger@items);\n    let full = count >= len(items);\n"), ("    } else { };\n    let items = array_span(ledger@items);\n    if (count < len(items)) {", "    } else { };\n    if (count < len(items)) {")],
    "if (full && !widen_items(ledger)) {", "広げる前の範囲 items を持ったまま widen_items が持ち主を入れ替える。使う行は store(element(items, count), item)")
neg('N34', 'L01', '二重の解放', [("    release_heap(rejects);\n    release_heap(items)\n}", "    release_heap(rejects);\n    release_heap(items);\n    release_heap(items)\n}")],
    "    release_heap(items)", "解放した items をもう一度解放する（end_ledger の3つ目の解放）", 0)
neg('N35', 'L03', '範囲の外', [("read(element(part, usize(3)))", "read(element(part, usize(4)))")],
    "read(element(part, usize(4)))", "4個の範囲の4番目（0から数えて）を読む")
neg('N36', 'L04', '範囲の外', [("        if (i < len(costs)) {\n            store(element(costs, i), unreachable_cost());", "        if (i <= len(costs)) {\n            store(element(costs, i), unreachable_cost());")],
    "store(element(costs, i), unreachable_cost());", "i が len(costs) と等しい時に書く")
neg('N37', 'L04', '漏れ', [("            release_heap(previous);\n            return Option<Route>::None;", "            return Option<Route>::None;")],
    "            return Option<Route>::None;", "二つ目の確保に失敗した腕で、previous が解放されずに関数を出る", 1)
neg('N38', 'L06', '入替えの後の古い範囲', [("    if (open_gap(editor, at, len(bytes))) {\n        let cells = array_span(editor@text);\n", "    let cells = array_span(editor@text);\n    if (open_gap(editor, at, len(bytes))) {\n")],
    "if (open_gap(editor, at, len(bytes))) {", "広げる前の範囲 cells を持ったまま open_gap が持ち主を入れ替える。使う行は copy_elements(subspan(cells, at, len(bytes)), bytes)")
neg('N39', 'L06', '桁あふれ', [("    if (at > used || size > used - at) {\n        return Outcome::Rejected;", "    if (size > used - at) {\n        return Outcome::Rejected;")],
    "if (size > used - at) {", "文の外の位置（D 99 1）で、used - at が0を下回る")
neg('N40', 'S09', '0割り', [("if (count == usize(0)) {", "if (count == usize(1)) {")],
    "let wide_mean = sum_all / n;", "空の測定値で n が0のまま割る")

assert len(N) == 40
recursive = {'L02', 'L05', 'S06', 'S07', 'S17', 'S19', 'S22', 'S33', 'L04'}
rows = ['番号\t元\t種類\t行\t再帰\t誤りの操作\t理由']
for name, base, kind, edits, mark, why, nth in N:
    s = (root / 'pos' / f'{base}.pank').read_text()
    for old, new in edits:
        assert s.count(old) == 1, (name, s.count(old), old)
        s = s.replace(old, new)
    hits = [i for i, line in enumerate(s.split('\n'), 1) if mark in line]
    if nth == 0:
        hits = [i for i in hits if s.split('\n')[i-1] == mark]; nth = 1
    assert len(hits) >= nth, (name, hits)
    if len(hits) > 1: print('several', name, base, hits, 'use', hits[nth-1])
    (root / 'neg' / f'{name}.pank').write_text(s)
    rows.append('\t'.join([name, base, kind, str(hits[nth-1]), 'yes' if base in recursive else 'no', s.split('\n')[hits[nth-1]-1].strip(), why]))
(root / 'expected_negative.tsv').write_text('\n'.join(rows) + '\n')
