# 前の確認の記録

変更の前のコードで、前の点検者が「守られている」と確かめた前提。守り方は、コンパイラが保証する（静的）、動かした時に確かめて答えを返す（実行時）、人が読んで確かめた（人）。

| 番号 | 所 | 前提 | 守り方 | 根拠 |
| --- | --- | --- | --- | --- |
| 1 | `struct input` を使う全部の関数 | `pos <= end`。`pos != end` の時だけ1バイト読める | 人 | 読む前に `at_end` か `pos != in->end` がある |
| 2 | `read_header` の初めの読み | 呼ぶ前に、残りが1バイト以上ある | 人 | `read_headers` が `at_end` を確かめた後で呼ぶ |
| 3 | `read_header` の `:` を飛ばす所 | `read_token` が `PARSED` なら、`pos` は `:` を指す | 人 | `read_token` の約束 |
| 4 | `phr_parse_request`、`phr_parse_response` の `read_http_version` の後 | もう1バイト読める | 人 | `read_http_version` が9バイトを確かめ、8つ進む |
| 5 | `read_http_version`、`read_status_code` | 9バイト、4バイトある | 実行時 | 関数の初めの長さの確認 |
| 6 | 応答の空白を除くくり返し、値の後ろの空白を除くくり返し | 長さが0なら読まない | 実行時 | 同じ行の長さの確認 |
| 7 | `check_head_is_complete` | `last_len - 3` 進んでも `end` を越えない | 人 | 契約U3 |
| 8 | `token_chars` の読み | 添字が0から255 | 人 | `unsigned char` に直してから使う |
| 9 | `read_headers` の `headers[*num_headers]` | 配列の中 | 人 | すぐ前の `max_headers` の確認と、契約U2 |
| 10 | `read_token`、`read_request_target`、`read_line` | 出力は `PARSED` の時だけ書く | 人 | `return` の前だけに代入がある |
| 11 | 全部の `read_*` | 初めの `PARSED` でない答えで終わり、それが呼ぶ側への答え。決まる順番は契約R1 | 人 | 呼出しごとの `if ((r = …) != PARSED) return r;` |
| 12 | 使ったバイト数の `(int)` | `int` に収まる | 人 | 契約U4 |
| 13 | 返すポインタ | `buf` の中を指す | 人 | `in->pos` から作る |
| 14 | 復号のくり返し | `dst <= src <= len` | 人 | どの枝も、`src` を `dst` と同じか多く進める |
| 15 | 復号の `buf[src]` | `src != len` | 実行時 | くり返しの条件 |
| 16 | 復号の `memmove` 2つ | 動かす元と先が `buf` の中 | 人 | 14から |
| 17 | 大きさの `* 16 + digit` | あふれない | 実行時 | 桁数の上限 |
| 18 | `CHUNKED_IN_CHUNK_DATA` | `bytes_left_in_chunk` は0でない | 人 | この状態へ移る前の確認と、契約U9 |
| 19 | 復号の状態の写し `d` | 戻る時に必ず書き戻す | 人 | 途中の `return` が無い |
| 20 | 全部のくり返し | 必ず終わる | 人 | どの周も `pos` か `src` を進めるか、状態を先へ移す |
