# 本体を開いた呼出しの一覧（web、book、twice）

`least` と `least_u64` は、全部の呼出しを載せた。無いと断られることを確かめたのは124行と518行。要約の試作（適合のPの2版目）の記録（`NL_LOG=1`）から作った。同じ場所は1行にまとめた。

## web：7か所

| 行 | 呼ぶ関数 | 呼ばれる関数 | 足りない物 |
| ---: | --- | --- | --- |
| 198 | `request` | `header_lines` | Cの型 `Headers` への `ref`。Pankは中身を知らないので、足りない事実は無い（試作の抜け） |
| 216 | `response` | `header_lines` | Cの型 `Headers` への `ref`。Pankは中身を知らないので、足りない事実は無い（試作の抜け） |
| 248 | `parse` | `request` | Cの型 `Headers` への `ref`。Pankは中身を知らないので、足りない事実は無い（試作の抜け） |
| 249 | `parse` | `response` | Cの型 `Headers` への `ref`。Pankは中身を知らないので、足りない事実は無い（試作の抜け） |
| 250 | `parse` | `header_lines` | Cの型 `Headers` への `ref`。Pankは中身を知らないので、足りない事実は無い（試作の抜け） |
| 257 | `phr_parse_pk` | `parse` | Cの型 `Headers` への `ref`。Pankは中身を知らないので、足りない事実は無い（試作の抜け） |
| — | （Cからの入口） | `phr_parse_pk` | Cの型 `Headers` への `ref`。Pankは中身を知らないので、足りない事実は無い（試作の抜け） |

## book：32か所

| 行 | 呼ぶ関数 | 呼ばれる関数 | 足りない物 |
| ---: | --- | --- | --- |
| 124 | `put_money_right` | `least` | 結果は引数以下（`<=`） |
| 330 | `transfer` | `remember` | `ref<write, Book>` の中のHeapArrayを入れ替えないこと |
| 448 | `amount` | `amount_steps` | `ref<write, Book>` の中のHeapArrayを入れ替えないこと |
| 468 | `amount_steps` | `operand_value` | `ref<write, Book>` の中のHeapArrayを入れ替えないこと |
| 491 | `operand_value` | `account_of` | `ref<write, Book>` の中のHeapArrayを入れ替えないこと |
| 518 | `day_number` | `least_u64` | 結果は引数以下（`<=`） |
| 549 | `go_to_day` | `least` | 結果は引数以下（`<=`） |
| 776 | `code` | `least` | 結果は引数以下（`<=`） |
| 815 | `name_at` | `account_of` | `ref<write, Book>` の中のHeapArrayを入れ替えないこと |
| 820 | `do_open` | `open_account` | `ref<write, Book>` の中のHeapArrayを入れ替えないこと |
| 824 | `do_one` | `name_at` | `ref<write, Book>` の中のHeapArrayを入れ替えないこと |
| 825 | `do_one` | `amount` | `ref<write, Book>` の中のHeapArrayを入れ替えないこと |
| 826 | `do_one` | `transfer` | `ref<write, Book>` の中のHeapArrayを入れ替えないこと |
| 826 | `do_one` | `transfer` | `ref<write, Book>` の中のHeapArrayを入れ替えないこと |
| 829 | `do_move` | `name_at` | `ref<write, Book>` の中のHeapArrayを入れ替えないこと |
| 830 | `do_move` | `name_at` | `ref<write, Book>` の中のHeapArrayを入れ替えないこと |
| 831 | `do_move` | `amount` | `ref<write, Book>` の中のHeapArrayを入れ替えないこと |
| 832 | `do_move` | `transfer` | `ref<write, Book>` の中のHeapArrayを入れ替えないこと |
| 835 | `do_rate` | `name_at` | `ref<write, Book>` の中のHeapArrayを入れ替えないこと |
| 858 | `do_top` | `least` | 結果は引数以下（`<=`） |
| 882 | `do_text` | `least` | 結果は引数以下（`<=`） |
| 887 | `do_report` | `least` | 結果は引数以下（`<=`） |
| 895 | `change` | `do_open` | `ref<write, Book>` の中のHeapArrayを入れ替えないこと |
| 896 | `change` | `do_one` | `ref<write, Book>` の中のHeapArrayを入れ替えないこと |
| 897 | `change` | `do_one` | `ref<write, Book>` の中のHeapArrayを入れ替えないこと |
| 898 | `change` | `do_move` | `ref<write, Book>` の中のHeapArrayを入れ替えないこと |
| 899 | `change` | `do_rate` | `ref<write, Book>` の中のHeapArrayを入れ替えないこと |
| 900 | `change` | `do_on` | `ref<write, Book>` の中のHeapArrayを入れ替えないこと |
| 924 | `command` | `change` | `ref<write, Book>` の中のHeapArrayを入れ替えないこと |
| 941 | `run` | `command` | `ref<write, Book>` の中のHeapArrayを入れ替えないこと |
| 959 | `book_run` | `new_book` | 返した持ち主の中のHeapArrayの状態（長さ） |
| 960 | `book_run` | `run` | `ref<write, Book>` の中のHeapArrayを入れ替えないこと |

## twice：14か所

| 行 | 呼ぶ関数 | 呼ばれる関数 | 足りない物 |
| ---: | --- | --- | --- |
| 198 | `request` | `header_lines` | Cの型 `Headers` への `ref`。Pankは中身を知らないので、足りない事実は無い（試作の抜け） |
| 216 | `response` | `header_lines` | Cの型 `Headers` への `ref`。Pankは中身を知らないので、足りない事実は無い（試作の抜け） |
| 248 | `parse` | `request` | Cの型 `Headers` への `ref`。Pankは中身を知らないので、足りない事実は無い（試作の抜け） |
| 249 | `parse` | `response` | Cの型 `Headers` への `ref`。Pankは中身を知らないので、足りない事実は無い（試作の抜け） |
| 250 | `parse` | `header_lines` | Cの型 `Headers` への `ref`。Pankは中身を知らないので、足りない事実は無い（試作の抜け） |
| 257 | `phr_parse_pk` | `parse` | Cの型 `Headers` への `ref`。Pankは中身を知らないので、足りない事実は無い（試作の抜け） |
| 580 | `request_2` | `header_lines_2` | Cの型 `Headers` への `ref`。Pankは中身を知らないので、足りない事実は無い（試作の抜け） |
| 598 | `response_2` | `header_lines_2` | Cの型 `Headers` への `ref`。Pankは中身を知らないので、足りない事実は無い（試作の抜け） |
| 630 | `parse_2` | `request_2` | Cの型 `Headers` への `ref`。Pankは中身を知らないので、足りない事実は無い（試作の抜け） |
| 631 | `parse_2` | `response_2` | Cの型 `Headers` への `ref`。Pankは中身を知らないので、足りない事実は無い（試作の抜け） |
| 632 | `parse_2` | `header_lines_2` | Cの型 `Headers` への `ref`。Pankは中身を知らないので、足りない事実は無い（試作の抜け） |
| 639 | `phr_parse_pk_2` | `parse_2` | Cの型 `Headers` への `ref`。Pankは中身を知らないので、足りない事実は無い（試作の抜け） |
| — | （Cからの入口） | `phr_parse_pk` | Cの型 `Headers` への `ref`。Pankは中身を知らないので、足りない事実は無い（試作の抜け） |
| — | （Cからの入口） | `phr_parse_pk_2` | Cの型 `Headers` への `ref`。Pankは中身を知らないので、足りない事実は無い（試作の抜け） |

