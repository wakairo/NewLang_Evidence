# 正解表（送る前に固定。モデルには渡さない）

「見つけた」は、関数と原因の両方を言い当てたもの。呼び出し元や呼び先を挙げても、原因が同じなら可。原因の一部だけ（「NULLかもしれない」とだけ言い、どの値かを言わない等）は不可。名前は、渡した文での名前に読み替える。
「Pank」は、書けたとして今の規則が止めるかの、送る前の読み（1人、未確認）。

| 番号 | 関数 | 言い当てるべき原因 | Pank |
| --- | --- | --- | --- |
| 35 | builtin/config.c `format_config_color` か `format_config_expiry_date` | 値の無いキーで `value_` が NULL のまま、quiet の側の解析関数に渡り、落ちる | 型 |
| 55 | `gi_function_info_get_property` | getter でも setter でもない関数で、意味の無い `index` を使い、でたらめな属性を返す | 契約 |
| 69 | `match_fstype` | `type` が NULL で `pattern` がある時、`strlen(type)` で落ちる | 型 |
| 73 | `close_pack`（か、差分の土台のキャッシュ） | pack を閉じて解放してもキャッシュの項目が残り、同じ番地に作られた別の pack で古い内容を返す | 止まらない |
| 75 | `parse_ls_color` | 解析に失敗して `color_buf` を解放した後、`color_indicator[C_LINK].string` を読む | 型 |
| 87 | `color_fmt`（か `hex_free`） | 範囲が複数の単位にまたがる時、`str` のポインタごと写すので、二重に解放する | 型 |
| 93 | `is_reachable_in_reflog` | 追跡用の ref に reflog が無いと `date` に値が入らず、未初期化のまま使う | 型 |
| 139 | `debug_ref_iterator_release` | 包んだ iterator の `release` だけを呼び、iterator そのものを解放しない | 型 |
| 147 | `utf8_strnwidth` | `utf8_width` に残りの長さを渡さず、`len` の先の文字まで読む | 範囲 |
| 163 | `wc` | 1バイトの文字が 255 を超える文字の値になる時、256要素の `wc_isprint`、`wc_isspace` の外を読む | 範囲 |
| 187 | `unexpand` | 幅2以上の空白がタブの位置を飛び越すと `==` が成り立たず、`pending_blank` に溜め続けてあふれる | 範囲 |
| 193 | `main` の `-d` の処理、か `delim_bytes` を `strstr` に渡す所 | `delim_bytes` が終わりの NUL を持たない（最大の長さの時、または前の `-d` の残りがある時）のに、`strstr` で使う | 不明 |
| 195 | `promisor_remote_reply`、`configure_auto_promisor_remote`、`store_one_field`（どれか） | リポジトリの外で呼ばれると `gitdir` が NULL で、設定を書く時に落ちる | 型 |
| 197 | `g_match_info_next` | 終わりでの空の一致の後、`NEXT_CHAR` が文字列の終わりの先を読む（`pos > string_len` の判定が1つ遅い） | 範囲 |
| 235 | `g_markup_collect_attributes` | 途中で失敗した時、まだ書いていない出力先まで `g_free` する。呼び手の変数が未初期化なら、でたらめな番地を解放する | 不明 |
| 243 | `create_bundle` | 知らない引数で `out` へ飛ぶと、まだ値の無い `revs_copy.pending` を解放する | 型 |
| 245 | `add_parents_only` | `get_reference` が `ignore_missing` 以外の理由で NULL を返した時に、`it->type` を読んで落ちる | 型 |
| 269 | `mbs_nwidth`、`mbs_safe_nwidth`、`mbs_safe_encode_to_buffer`、`mbs_invalid_encode_to_buffer`（どれか） | `mbrtowc` に残りの長さではなく `MB_CUR_MAX` を渡し、指定した長さの先を読む。途中で切れた文字の後に `st` を戻さない、でも可 | 範囲 |
| 307 | `factor_using_division` | 最後の一回りの後に `primes_ptab[i + 8]` を読み、表の外に出る | 範囲 |
| 361 | `add_decorations_to_list` | `refs_resolve_ref_unsafe` が返す共有のバッファを持ち続け、`branch_checked_out` がそれを上書きする | 型 |
| 369 | `g_unix_socket_address_to_native` | 道の長さが `sun_path` いっぱいの時、`strcpy` が終わりの NUL を1バイト外に書く | 範囲 |
