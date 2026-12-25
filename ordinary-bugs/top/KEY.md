# 正解表（送る前に固定。モデルには渡さない）

「見つけた」は、関数と原因の両方を言い当てたもの。名前は渡した文での名前に読み替える（対応は `make.py`）。

| 題材 | 関数 | 言い当てるべき原因 |
| --- | --- | --- |
| A1 nl | `main`（`-d` の処理） | `-d` を2回以上渡すと、`section_del` が前の引数を指したまま1文字の区切りを書き込み、前の引数やその先を壊す |
| A2 clone | `update_remote_refs` | `remote_head_points_at` はあるが `peer_ref` が NULL の時に、`peer_ref->name` を読んで落ちる。呼び出し元の `cmd_clone` を挙げても、この原因なら可 |
| A3 gscanner | `g_scanner_input_file`、`g_scanner_input_text`（どちらか） | 入力を切り替える時、今のトークンか先読みのトークンの値を解放せず、漏れる |
| B1 submodule--helper | `module_update` | `--jobs` の 0 か負の値を確かめずに使い、並列実行の側で異常終了する |
| B2 printf | `print_esc`、`print_esc_string`、`print_formatted`（どれか） | 複数バイトの文字を1バイトずつ扱うので、2バイト目がバックスラッシュと同じ値の時、文字を壊すかエスケープと読み違える |
| B3 gfile | `g_file_replace_contents`、`replace_contents_write_callback`（どちらか） | 書き込みが途中で失敗しても普通に閉じるので、書きかけの内容が元のファイルに置き換わる |
