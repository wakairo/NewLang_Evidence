# 40関数の表（第10回、測る前。コンパイラ main `5c5ecc33`）

「最初の停止」は、並べた不足の1つ目だけを含む最小の例（`v2478/recheck/caps`）を今のmainへ通した時の診断。**関数の全体を書いて止まった所ではない。** 書ける7つは全体を通した。

| 関数 | 最初の停止 | ほかに要るもの | 今回（範囲の引数）だけで届くか | 実測 |
| --- | --- | --- | --- | --- |
| c01 `do_connect` | 外：`P11-DECLARATION` | void*。connect、cf->ctx | 関係しない | まだ書けない |
| c05 `cshutdn_wait` | 保存する範囲：`（例は無い）` | なし。スタックの配列を指す範囲を struct に入れて渡す（cpfds） | 関係しない | まだ書けない |
| c13 `imap_perform` | 文字列：`P2-LEXICAL-UNSUPPORTED` | struct内のバッファ、void*。mailbox などの持ち主を struct に持つ。キーで引く meta | 関係しない | まだ書けない |
| c14 `Curl_llist_destroy` | リスト：`（例は無い）` | 関数ポインタ | 関係しない | まだ書けない |
| c15 `curl_mime_headers` | リスト：`（例は無い）` | 持ち主を置き換えるフィールド | 関係しない | まだ書けない |
| c16 `mime_file_read` | 外：`P11-DECLARATION` | void*、範囲の引数、関数ポインタ | 届かない。外、void*、関数ポインタが残る | まだ書けない |
| c19 `Curl_pgrsSendPause` | — | — | すでに書ける | native（`fns/c19.c.nl`） |
| c20 `cr_buf_total_length` | void*：`USIZE-LESS-THAN-SOURCE-PRECISION` | なし | 関係しない | まだ書けない |
| c27 `auth_digest_string_quoted` | 文字列：`P2-LEXICAL-UNSUPPORTED` | 実行時長の確保、失敗しうる確保を返す | 関係しない | まだ書けない |
| c42 `Curl_ssl_free_certinfo` | 実行時長の確保：`P3-UNKNOWN-CALLEE` | リスト、struct内のバッファ | 関係しない | まだ書けない |
| c43 `multissl_version` | 書き換わるstatic：`P11-DECLARATION` | 関数ポインタ、固定文字列、struct内の配列、範囲の引数、文字列 | 届かない。書き換わるstatic、関数ポインタ、固定文字列、struct内の配列、文字列が残る | まだ書けない |
| c48 `ws_send_raw_blocking` | 範囲の引数：`P2-SYNTAX-UNSUPPORTED` | 固定文字列。failf へ渡す文。前回は「バッファだけ」に入れていた（訂正） | 届かない。固定文字列が残る | まだ書けない |
| m10 `getutxent` | — | — | すでに書ける | native（`fns/m10.nl`） |
| m26 `sinpi` | 浮動小数点：`P5-EXPECTED-EXPRESSION` | なし | 関係しない | まだ書けない |
| m30 `setprotoent` | 書き換わるstatic：`P11-DECLARATION` | なし | 関係しない | まだ書けない |
| m35 `lsearch` | void*：`USIZE-LESS-THAN-SOURCE-PRECISION` | 関数ポインタ、範囲の引数 | 届かない。void*、関数ポインタが残る | まだ書けない |
| m38 `siglongjmp` | 外：`P11-DECLARATION` | 戻らない呼出し。longjmp。途中の関数を飛び越すので、普通の外部関数の呼出しでは表せない | 関係しない | まだ書けない |
| m45 `tcflow` | 外：`P11-DECLARATION` | 可変長引数。ioctl(int, int, ...) | 関係しない | まだ書けない |
| m48 `nanosleep` | — | — | すでに書ける | native（`fns/m48.b.nl`） |
| s10 `sqlite3_complete` | 文字列：`P2-LEXICAL-UNSUPPORTED` | なし | 関係しない | まだ書けない |
| s25 `sqlite3MemRoundup` | — | — | すでに書ける | native（`fns/s25.nl`） |
| s28 `sqlite3NoopMutex` | 関数ポインタ：`AVS-DECL-COMMA` | 定数の表 | 関係しない | まだ書けない |
| s35 `winSeekFile` | 外：`P11-DECLARATION` | 固定文字列、文字列 | 関係しない | まだ書けない |
| s46 `sqlite3VdbeMemSetText` | 文字列：`P2-LEXICAL-UNSUPPORTED` | void*、関数ポインタ、実行時長の確保、struct内のバッファ、失敗しうる確保を返す | 関係しない | まだ書けない |
| s47 `vdbeSorterBlockDebug` | 外：`P11-DECLARATION` | 文字列、固定文字列、可変長引数。fprintf | 関係しない | まだ書けない |
| s48 `sqlite3WalWriteLock` | — | — | すでに書ける | native（`fns/s48.b.nl`） |
| z01 `adler32` | 範囲の引数：`P2-SYNTAX-UNSUPPORTED` | 無いことがある範囲。buf が NULL なら初期値を返す契約 | **届く見込み。** `adler32_z` も含めて、試作で定義が通った。短い範囲での呼出しと `None` が残る（`../adler32/CONTRACT.md`） | まだ書けない |
| z12 `write_table` | 範囲の引数：`P2-SYNTAX-UNSUPPORTED` | 固定文字列、外、可変長引数。fprintf | 届かない。固定文字列、外、可変長引数が残る | まだ書けない |
| z15 `deflateParams` | 関数ポインタ：`AVS-DECL-COMMA` | 定数の表 | 関係しない | まだ書けない |
| z20 `gzclose` | 失敗しうる確保を返す：`OPTION-TYPE-PROFILE` | なし。持ち主つきの Option の引数 | 関係しない | まだ書けない |
| z23 `gz_decomp` | struct内のバッファ：`PRODUCT-MEMBER-TYPE` | 固定文字列、保存する範囲 | 関係しない | まだ書けない |
| z24 `gz_load` | 範囲の引数：`P2-SYNTAX-UNSUPPORTED` | 外、固定文字列、errno。read の後に errno を読み書きする。errno はCのマクロ | 届かない。外、固定文字列、errnoが残る | まだ書けない |
| z25 `gzdirect` | — | — | すでに書ける | native（`fns/z25.nl`） |
| z32 `inflateGetDictionary` | 範囲の引数：`P2-SYNTAX-UNSUPPORTED` | 無いことがある範囲、struct内のバッファ。window は struct が持つ。dictionary は NULL も可 | 届かない。struct内のバッファが残る | まだ書けない |
| z39 `bi_flush` | struct内のバッファ：`PRODUCT-MEMBER-TYPE` | なし。pending_buf。put_byte はマクロなので本文に含めた | 関係しない | まだ書けない |
| z42 `pqdownheap` | 範囲の引数：`P2-SYNTAX-UNSUPPORTED` | struct内の配列。heap、depth。tree は長さの付かないポインタ | 届かない。struct内の配列が残る | まだ書けない |
| z43 `scan_tree` | 範囲の引数：`P2-SYNTAX-UNSUPPORTED` | struct内の配列。bl_tree。tree は長さの付かないポインタ | 届かない。struct内の配列が残る | まだ書けない |
| z45 `zcalloc` | void*：`USIZE-LESS-THAN-SOURCE-PRECISION` | 実行時長の確保、書き換わるstatic | 関係しない | まだ書けない |
| z46 `zcfree` | 外：`P11-DECLARATION` | void* | 関係しない | まだ書けない |
| z47 `zcfree` | — | — | すでに書ける | native（`fns/z47.b.nl`） |

## 数え直し

| 足すもの | 提言の再集計 | 照合後 | 増える関数 |
| --- | --- | --- | --- |
| 今回：範囲の引数（`Option` つき） | 8 | **8** | z01 |
| ＋実行時長の確保と、`struct` 内のバッファ（第11回の案） | 10 | **10** | z01 z32 z39 |
| 　＋伸び縮みするリスト（採用決定、未実装） | 11 | **11** | c42 z01 z32 z39 |
| 　＋外部関数の呼出し | 12 | **10** | z01 z32 z39 |
| 　　＋可変長引数と `errno`（短いCの包みで代用できる） | 12 | **11** | m45 z01 z32 z39 |
| 　＋外部関数＋固定文字列 | 15 | **11** | c48 z01 z32 z39 |
| 　　＋可変長引数と `errno` | 15 | **14** | c48 m45 z01 z12 z24 z32 z39 |
| 　（外部関数なしで）＋固定文字列 | 11 | **11** | c48 z01 z32 z39 |
| 　（外部関数なしで）＋`struct` 内の配列 | 12 | **12** | z01 z32 z39 z42 z43 |

「提言の再集計」は `../../estimate/needs2.tsv` のまま数えた値で、提言の10、12、15と一致する。「照合後」は `needs3.tsv` の5件を足した値。関数の分類は1人の読み。

## 不足ごとの数

| 不足 | 関わる関数 | それだけで止まる関数 |
| --- | --- | --- |
| 範囲の引数 | 10 | — |
| 外 | 9 | — |
| void* | 8 | c20 |
| 文字列 | 7 | s10 |
| 関数ポインタ | 7 | — |
| 固定文字列 | 7 | — |
| struct内のバッファ | 6 | z39 |
| 実行時長の確保 | 4 | — |
| 可変長引数 | 3 | — |
| リスト | 3 | — |
| 失敗しうる確保を返す | 3 | z20 |
| struct内の配列 | 3 | — |
| 書き換わるstatic | 3 | m30 |
| 無いことがある範囲 | 2 | — |
| 保存する範囲 | 2 | c05 |
| 定数の表 | 2 | — |
| 浮動小数点 | 1 | m26 |
| 持ち主を置き換えるフィールド | 1 | — |
| errno | 1 | — |
| 戻らない呼出し | 1 | — |

## 第11回の案の後に、何を足すと一番増えるか

- 1つ：12/40。1通り：struct内の配列
- 2つ：13/40。13通り：外＋void* ／ void*＋文字列 ／ void*＋struct内の配列 ／ void*＋書き換わるstatic
- 3つ：15/40。10通り：外＋void*＋文字列 ／ 外＋void*＋関数ポインタ ／ 外＋void*＋struct内の配列 ／ 外＋void*＋書き換わるstatic
