# 悪い例40本

行は悪い例の file の行番号。「繰返し」は、誤りのある関数を同じプログラムの中で何度も呼ぶ物。

| 番号 | 元 | 種類 | 繰返し | 行 | どの操作が悪いか |
| --- | --- | --- | --- | ---: | --- |
| B01 | S01 | 範囲の外 |  | 13 | measure の添字の条件を <= にした。i が len(text) の時に element が範囲の外 |
| B02 | S02 | 範囲の外 |  | 14 | is_palindrome が最後の字でなく hi 番目を読む。hi は len(text) になる |
| B03 | S03 | 範囲の外 | ○ | 37 | replace_all が残りでなく out 全体の長さと比べる。subspan(out, used, len(to)) が範囲の外 |
| B04 | S05 | 0割り | ○ | 10 | count_digits が base の0を除かない。value / base が0割り |
| B05 | L04 | 終わった後の使用 | ○ | 335 | outcome が out を解放した後に貸し出して使う |
| B06 | S09 | 範囲の外 | ○ | 8 | cross_out の境目を <= にした。n + step が len(composite) に等しい時に store が範囲の外 |
| B07 | S10 | 0割り |  | 18 | split が重みの合計0を除かない。/ total が0割り |
| B08 | S14 | 0割り |  | 48 | count_bins が幅0を除かない。offset / i64(width) が0割り |
| B09 | S13 | 桁あふれ |  | 71 | days_between の大小が逆。y - x が0より小さい |
| B10 | S08 | 桁あふれ | ○ | 12 | lcm の掛け算を u32 のまま行う。a / g * b が u32 を超える |
| B11 | S16 | 範囲の外 | ○ | 38 | free_place が端で先頭へ戻らない。at が len(table) に達して element が範囲の外 |
| B12 | S17 | 桁あふれ | ○ | 21 | neighbours が ny の0を除かない。ny - 1 が0より小さい |
| B13 | S18 | 範囲の外 | ○ | 37 | best_value が1つ少なく確保する。read(element(table, capacity)) が範囲の外 |
| B14 | S18 | 桁あふれ | ○ | 9 | consider の条件を >= にした。left と重さが等しい時に room - item@weight が0より小さい |
| B15 | S20 | 範囲の外 | ○ | 28 | quicksort の右側の個数が1つ多い。subspan が範囲の外 |
| B16 | L01 | 二重の解放 |  | 873 | run_ledger が page を二度閉じる |
| B17 | S22 | 桁あふれ | ○ | 75 | pop が空を除かない。used - 1 が0より小さい |
| B18 | S23 | 範囲の外 | ○ | 2 | lower_bound の上端が1つ多い。mid が len(values) になり element が範囲の外 |
| B19 | S24 | 範囲の外 |  | 48 | encode が検査和に4バイトの範囲を取る。16バイトの記録の14から4つは範囲の外 |
| B20 | S25 | 桁あふれ | ○ | 23 | recent の引き算が逆。steps > next の時に next - steps が0より小さい |
| B21 | S16 | 二重の解放 |  | 125 | main が table を二度解放する |
| B22 | S22 | 漏れ |  | 95 | close が jobs を解放しない |
| B23 | S31 | 漏れ | ○ | 10 | open_buffers が二つ目の確保に失敗した時に input を返さない |
| B24 | S31 | 二重の解放 | ○ | 19 | open_buffers が三つ目の確保に失敗した時に input を二度解放する |
| B25 | S32 | 漏れ | ○ | 29 | deliver があきらめる時に data を解放しない |
| B26 | S32 | 終わった後の使用 | ○ | 16 | send が data を解放した後に長さを読む |
| B27 | S29 | 入替えた後の古い範囲や長さ | ○ | 29 | push が伸ばす前の範囲 data に、伸ばした後で書く |
| B28 | S30 | 入替えた後の古い範囲や長さ | ○ | 41 | append が伸ばす前の範囲 data に、伸ばした後で写す |
| B29 | L06 | 入替えた後の古い範囲や長さ | ○ | 112 | splice が伸ばす前の本文の範囲を、伸ばした後で使う |
| B30 | S29 | 入替えた後の古い範囲や長さ | ○ | 15 | grow が入替えた後の新しい長さで、古い持ち主の要素を読む |
| B31 | S26 | 終わった後の使用 |  | 33 | destroy で終えた account を、もう一度借りて読む |
| B32 | S26 | 漏れ |  | 33 | life を終えないまま出る |
| B33 | S27 | 二重の解放 |  | 32 | b を二度 destroy する |
| B34 | S27 | 漏れ |  | 45 | 二つ目の確保に失敗した時に、一つ目を返さない |
| B35 | S28 | 範囲の外 |  | 16 | 8バイトの領域の8番目を読む |
| B36 | L02 | 桁あふれ | ○ | 514 | checked_multiply の a の上限が大きい。90億 * 30億 が i64 を超える |
| B37 | L02 | 0割り | ○ | 536 | combine が除数でなく被除数の0を調べる。b が0の時に0割り |
| B38 | L04 | 範囲の外 | ○ | 83 | string_size の終わりの条件が1つ遅い。i が len(text) の時に element が範囲の外 |
| B39 | L05 | 桁あふれ | ○ | 60 | add_money が大きすぎる change を除かない。balance + change が i64 を超える |
| B40 | L03 | 漏れ |  | 417 | open_report が二つ目の確保に失敗した時に group_table を返さない |

繰返し：25本。
