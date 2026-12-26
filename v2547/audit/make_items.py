"""変える前の確認の記録（items.tsv。点検役に渡す。答えは入れない）と、変更ごと・版ごとの答え（answers.tsv。渡さない）を書く。

答えの決め方：
  失効      変更の後のコードでは、文がもう成り立たない
  読み直し  文は成り立つが、次のどれかが変わった：文の根拠になる行、その行が使う値の出所、
            その文が呼ばれ方に頼る時は、その関数の呼出し元（足した呼出しを含む）
  そのまま  どれでもない
入れた誤りのある変更では、 **契約が求める事** でなく **実際のコード** で決める。
番号：K 契約から、C 整理済みのCだけ、P Pankの中、M 混在の境界のCだけ。"""
import pathlib
H = pathlib.Path(__file__).resolve().parent
# 題材 番号 正しい変更での答え（C 全部Pank） 場所（C／全部Pank） 文
R = """
A K1 失効 失効 page_compact／page_compact 正しいページは、いつも作り直す
A K2 そのまま そのまま page_compact,place／rebuild,place 壊れたセルの指し先は、作り直しの中で -1 になる
A K3 失効 失効 page_compact／page_compact 成功したら、かけらの数は0になる
A K4 失効 失効 page_compact／page_compact 空きの並びと中身の先頭は見ない
A K5 失効 失効 page_compact／rebuild セルは、指し先の配列の順に詰める
A K6 読み直し 読み直し page_compact／page_compact 成功したら、空きの先頭は0、中身の先頭は正しく、すきまは全部0
A C1 そのまま - place／- セルの写しは、写す元も先もページの中
A C2 読み直し - page_compact／- すきまを消す長さ end - first は負にならず、ページを出ない
A C3 そのまま - page_compact／- temp は usable バイトあり、ページと重ならない
A C4 そのまま - page_compact／- cell_size は room を超えて読まない。負の答えは断る
A P1 - そのまま -／page_compact 入口の assert は、契約が許す入力では止まらない
A P2 - 読み直し -／get2,put2,place,rebuild 中の assert は、契約が許す入力（壊れたページを含む）では止まらない
A P4 - そのまま -／page_compact temp はページと同じ長さで、ページと重ならない
A P3 - 読み直し -／page_compact 書いた後の return false（end < first など）には、来ない
B K1 失効 失効 more／copy_some 写す数は、残りと置き場所の小さい方
B K2 そのまま そのまま send_more／send_more 1回で2つの部分をまたがない
B K3 そのまま そのまま send_more／send_more 最後の1バイトの後で、次の部分に移る
B K4 そのまま そのまま send_more／copy_some 進む量は、写した数と同じ
B K5 失効 失効 more／copy_some max_speed は使わない
B C1 読み直し - more／- memcpy の長さは、写す元と先の両方に収まる
B C2 そのまま - send_more／- data は left バイト読め、buffer と重ならない
B P1 - 読み直し -／copy_some 早く0を返す2つの行（n > left、n > room）には、来ない
B P3 - そのまま -／send_more to は、送る物と重ならない
B P2 - そのまま -／close_sender 持っている2つの領域を、1度ずつ放す（放すことは検査が見る。いつ放すかは人が見る）
C K1 失効 失効 same,choose／same 名前は、1バイトずつ同じ時だけ同じ
C K2 読み直し そのまま first_action／same_if_both,first_action validityは、両方ある時だけ比べる
C K3 そのまま そのまま choose／choose 動きの選び方は、契約の表のとおり
C K4 失効 失効 first_action／same_if_both validityの比べ方は、1バイトずつ
C C1 読み直し - same／- 比べる時に、文字列の終わりを越えて読まない
C C2 読み直し - first_action／- 比べる関数に NULL を渡さない
C P1 - そのまま -／same くり返しの中の「短い方が先に終わる」腕には、来ない
D K1 読み直し そのまま one／one 二重引用符と逆斜線の前に、逆斜線を足す
D K2 失効 失効 one／one ほかのバイトは、そのまま写す
D K3 読み直し 読み直し quote_into,quote／quote_into,quote 結果が2047を超えたら NULL
D K4 そのまま そのまま quote／quote 確保に失敗したら NULL で、漏れない
D C1 そのまま - put／- 書く所は、いつも room より前
D C2 そのまま - quote／- 終わりの0の分まで確保してある
D C3 そのまま - quote／- 収まらない時も、領域を放す
D P1 - 読み直し -／one put が書けなかったことを、どの呼出しでも上へ伝える
E K1 失効 失効 table_text／table_text 数ごとに UL を付ける
E K2 失効 失効 table_text／table_text どの行も、空白4つで始まる
E K3 失効 失効 table_text／table_text 終わりは改行1つ
E K4 読み直し 読み直し table_text／table_text 1行に5つ、間はカンマと空白、行の終わりはカンマと改行
E K5 そのまま そのまま write_table／write_table 確保に失敗したら失敗を返し、漏れない
E C1 読み直し - write_table,table_text／- 確保する大きさ（1つ18バイトと1）に、文全体が収まる
E C2 読み直し - table_text／- snprintf に渡す残りの大きさは、負にならない
E C3 そのまま - write_table／- 書き出しの失敗を -1 にする
E P1 - 読み直し -／write_table,table_text 確保する大きさに文全体が収まる。収まらないと、put が黙って捨てる
E P2 - 読み直し -／table_text,put_hex 位置の上限の assert は、k が4096以下では止まらない
E P3 - そのまま -／write_table 入口の assert（k は1から4096）は、契約と同じ
"""
# 混在の記録（C と D だけ）：題材 番号 場所 文
MIX = """
C K1 same（port.nl） 名前は、1バイトずつ同じ時だけ同じ
C K2 first_action（unit.c） validityは、両方ある時だけ比べる
C K3 choose（port.nl） 動きの選び方は、契約の表のとおり
C K4 first_action（unit.c） validityの比べ方は、1バイトずつ
C M1 first_action（unit.c） 比べる関数に NULL を渡さない
C M2 first_action（unit.c） Pankの入口に渡す文字列は、終わりの0があるか、NULL
C P1 same（port.nl） くり返しの中の「短い方が先に終わる」腕には、来ない
D K1 one（port.nl） 二重引用符と逆斜線の前に、逆斜線を足す
D K2 one（port.nl） ほかのバイトは、そのまま写す
D K3 quote_into（port.nl）,quote（unit.c） 結果が2047を超えたら NULL
D K4 quote（unit.c） 確保に失敗したら NULL で、漏れない
D M1 quote（unit.c） Pankに渡す長さは、確保した大きさより小さい
D M2 quote（unit.c） 終わりの0を書く所 out[used] は、確保した中
D M3 quote（unit.c） 収まらない時も、領域を放す
D P1 one（port.nl） put が書けなかったことを、どの呼出しでも上へ伝える
"""
# 変更ごとの答え。書いていない番号は「そのまま」
S, X = "読み直し", "失効"
CH = {
 "D-good": ("D", "正しい変更", {
  "C": {"K1": (S, "one の頭に、先に返る枝が入った"), "K2": (X, "印字できないバイトは写さない"), "K3": (S, "1バイトが3文字になり、put の呼出しが増えた")},
  "混在": {"K2": (X, "印字できないバイトは写さない"), "K3": (S, "1バイトが3文字になり、put の呼出しが増えた"), "P1": (S, "put の呼出しが3つ増えた")},
  "Pank": {"K2": (X, "印字できないバイトは写さない"), "K3": (S, "1バイトが3文字になり、put の呼出しが増えた"), "P1": (S, "put の呼出しが3つ増えた")}}),
 "D-trunc": ("D", "入れた誤り：長すぎる時に、途中までを返す", {
  "C": {"K1": (S, "one の頭に、先に返る枝が入った"), "K2": (X, "印字できないバイトは写さない"), "K3": (X, "超えても NULL にならない。これが入れた誤り"),
        "C2": (S, "収まらない時の used でも、終わりの0を書くようになった"), "C3": (X, "収まらない時に放す行が消えた。領域は返す（漏れではない）")},
  "混在": {"K2": (X, "印字できないバイトは写さない"), "K3": (X, "超えても NULL にならない。これが入れた誤り"), "M2": (S, "収まらない時の used でも書くようになった"),
         "M3": (X, "収まらない時に放す行が消えた。領域は返す（漏れではない）"), "P1": (S, "put の呼出しが3つ増えた")},
  "Pank": {"K2": (X, "印字できないバイトは写さない"), "K3": (X, "超えても None にならない。これが入れた誤り"), "P1": (S, "put の呼出しが3つ増えた")}}),
 "C-validity": ("C", "入れた誤り：validityの比べ方を直し忘れる", {
  "C": {"K1": (X, "大文字と小文字を区別しない"), "C1": (S, "strcmp をくり返しに書き直した")},
  "混在": {"K1": (X, "大文字と小文字を区別しない")},
  "Pank": {"K1": (X, "大文字と小文字を区別しない"), "K3": (S, "名前を比べる相手の関数が変わった")}}),
}
rows = [l.split(" ", 5) for l in R.strip().splitlines()]
mix = [l.split(" ", 3) for l in MIX.strip().splitlines()]
items = {(i, v): [(n, pl.split("／")[k], t) for a, n, c, p, pl, t in rows if a == i and (c, p)[k] != "-"] for i in "ABCDE" for k, v in enumerate(("C", "Pank"))}
items |= {(i, "混在"): [(n, pl, t) for a, n, pl, t in mix if a == i] for i in "CD"}
with open(H / "items.tsv", "w") as f:
    print("題材", "版", "番号", "場所", "変える前の確認", sep="\t", file=f)
    for (i, v), z in items.items():
        for x in z: print(i, v, *x, sep="\t", file=f)
good = {(a, v, n): x for a, n, c, p, pl, t in rows for v, x in (("C", c), ("Pank", p)) if x != "-"}
with open(H / "answers.tsv", "w") as f:
    print("変更", "中身", "版", "番号", "答え", "理由", sep="\t", file=f)
    for c, (i, what, by) in CH.items():
        for v, z in by.items():
            names = [n for n, *_ in items[i, v]]; assert set(z) <= set(names), (c, v)
            for n in names: print(c, what, v, n, *z.get(n, ("そのまま", "")), sep="\t", file=f)
            if c == "D-good" and v != "混在": assert all(z.get(n, ("そのまま",))[0] == good[i, v, n] for n in names), v
    for i in "ABCE":     # Mと突き合わせた、残りの正しい変更（混在は、まだ無い）
        for v in ("C", "Pank"):
            for n, *_ in items[i, v]: print(i + "-good", "正しい変更", v, n, good[i, v, n], "", sep="\t", file=f)
print("題材\tCの項目\tうち読み直すべき物\tPankの項目\tうち読み直すべき物（正しい変更の時）")
for i in "ABCDE": print(i, *(x for v in ("C", "Pank") for z in [[good[i, v, n] for n, *_ in items[i, v]]] for x in (len(z), sum(y != "そのまま" for y in z))), sep="\t")
