"""変える前の確認の記録と、答え（変更で そのまま／読み直し／失効 のどれになるか）を items.tsv に書く。
読み直し：文は成り立ちうるが、支えるコードが変わった。失効：文がもう成り立たない。
版：K 両方に同じ（契約の節）、C 整理済みのCだけ、P 全部Pankだけ。場所は「C／Pank」。"""
R = """
A K1 失効 page_compact／page_compact 正しいページは、いつも作り直す
A K2 そのまま page_compact,place／rebuild,place 壊れたセルの指し先は、作り直しの中で -1 になる
A K3 失効 page_compact／page_compact 成功したら、かけらの数は0になる
A K4 失効 page_compact／page_compact 空きの並びと中身の先頭は見ない
A K5 失効 page_compact／rebuild セルは、指し先の配列の順に詰める
A K6 読み直し page_compact／page_compact 成功したら、空きの先頭は0、中身の先頭は正しく、すきまは全部0
A C1 そのまま place／- セルの写しは、写す元も先もページの中
A C2 読み直し page_compact／- すきまを消す長さ end - first は負にならず、ページを出ない
A C3 そのまま page_compact／- temp は usable バイトあり、ページと重ならない
A C4 そのまま page_compact／- cell_size は room を超えて読まない。負の答えは断る
A P1 読み直し -／page_compact 入口の assert は、契約が許す入力では止まらない
A P2 そのまま -／get2,put2,place,rebuild 中の assert は、契約が許す入力（壊れたページを含む）では止まらない
A P3 読み直し -／page_compact 書いた後の return false（end < first など）には、来ない
B K1 失効 more／copy_some 写す数は、残りと置き場所の小さい方
B K2 そのまま send_more／send_more 1回で2つの部分をまたがない
B K3 そのまま send_more／send_more 最後の1バイトの後で、次の部分に移る
B K4 そのまま send_more／copy_some 進む量は、写した数と同じ
B K5 失効 more／copy_some max_speed は使わない
B C1 読み直し more／- memcpy の長さは、写す元と先の両方に収まる
B C2 そのまま send_more／- data は left バイト読め、buffer と重ならない
B P1 読み直し -／copy_some 早く0を返す2つの行（n > left、n > room）には、来ない
B P2 そのまま -／close_sender 持っている2つの領域を、1度ずつ放す（放すことは検査が見る。いつ放すかは人が見る）
C K1 失効 same,choose／same 名前は、1バイトずつ同じ時だけ同じ
C K2 そのまま first_action／same_if_both,first_action validityは、両方ある時だけ比べる
C K3 そのまま choose／choose 動きの選び方は、契約の表のとおり
C K4 失効 first_action／same_if_both validityの比べ方は、1バイトずつ
C C1 読み直し same／- 比べる時に、文字列の終わりを越えて読まない
C C2 読み直し first_action／- 比べる関数に NULL を渡さない
C P1 そのまま -／same くり返しの中の「短い方が先に終わる」腕には、来ない
D K1 そのまま one／one 二重引用符と逆斜線の前に、逆斜線を足す
D K2 失効 one／one ほかのバイトは、そのまま写す
D K3 読み直し quote_into,quote／quote_into,quote 結果が2047を超えたら NULL
D K4 そのまま quote／quote 確保に失敗したら NULL で、漏れない
D C1 そのまま put／- 書く所は、いつも room より前
D C2 そのまま quote／- 終わりの0の分まで確保してある
D C3 そのまま quote／- 収まらない時も、領域を放す
D P1 読み直し -／one put が書けなかったことを、どの呼出しでも上へ伝える
E K1 失効 table_text／table_text 数ごとに UL を付ける
E K2 失効 table_text／table_text どの行も、空白4つで始まる
E K3 失効 table_text／table_text 終わりは改行1つ
E K4 そのまま table_text／table_text 1行に5つ、間はカンマと空白、行の終わりはカンマと改行
E K5 そのまま write_table／write_table 確保に失敗したら失敗を返し、漏れない
E C1 読み直し write_table,table_text／- 確保する大きさ（1つ18バイトと1）に、文全体が収まる
E C2 読み直し table_text／- snprintf に渡す残りの大きさは、負にならない
E C3 そのまま write_table／- 書き出しの失敗を -1 にする
E P1 読み直し -／write_table,table_text 確保する大きさに文全体が収まる。収まらないと、put が黙って捨てる
E P2 読み直し -／table_text,put_hex 位置の上限の assert は、k が4096以下では止まらない
E P3 そのまま -／write_table 入口の assert（k は1から4096）は、契約と同じ
"""
rows = [l.split(" ", 4) for l in R.strip().splitlines()]
with open(__file__.replace("make_items.py", "items.tsv"), "w") as f:
    print("題材", "番号", "答え", "場所（C／Pank）", "変える前の確認", sep="\t", file=f)
    for r in rows: assert len(r) == 5 and r[2] in ("そのまま", "読み直し", "失効"), r; print(*r, sep="\t", file=f)
print("題材", "Cの項目", "うち読み直すべき物", "Pankの項目", "うち読み直すべき物", sep="\t")
for i in "ABCDE":
    s = [[r for r in rows if r[0] == i and r[1][0] in "K" + v] for v in "CP"]
    print(i, *(x for t in s for x in (len(t), sum(r[2] != "そのまま" for r in t))), sep="\t")
