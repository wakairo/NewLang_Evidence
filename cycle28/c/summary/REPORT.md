# 第28回の関数要約試験

固定main `0a4864c91a5b9d7176f55df9ffaa9de554be9e1d`、GCC 14.2 Release frontend-only。A/Bは第27回の公開入力6本を再測定。Cは二つの別領域の `next` を書き換える小対照。 [A/Bの原本](https://github.com/wakairo/NewLang_Evidence/tree/75054a6e84854054a91eb7cb97f6f9033a369ffb/advisor-probes/compiler-0a4864c9/summaries) · [Mの範囲裁定](https://github.com/wakairo/NewLang_Evidence/blob/9b8037435f46e76c42dfb61a6a8acc29c562afbf/cycle28_m/SUMMARY-FLOOR.md)

| 事前の段階 | 結果 |
| --- | --- |
| 1・2　生成・独立保存 | `--audit-summaries` の関数レコードを各JSONに保存。Aの `choose`、Bの `grow` のレコードに所有者の由来・各退出の長さ相関は無い。Cの `relink` は両引数の書込み可、別領域、両 `next` への書込みを出力。 |
| 3・4　別プロセス・本体不在 | Cのみ。プロジェクト・本体・解析状態・コンパイラ実行ファイルを入れない、ネットワークを切った読取り専用コンテナで、JSONと狭いフレーム検査器を起動した。現行コンパイラの通常CHECKにこのJSONを入力する入口はない。 |
| 5・6　呼出し後・正負の区別 | 別領域の `tag` 2件はフレーム保持、両 `next` は変更扱い。代入後の正確な値はJSONに無く未確認。同一領域はシリアライズされた要約の前提に合わない。通常の本体付き検査は同一領域の対照を受理し、監査ログは要約の適用比較を「同じstorageの可能性がある」と見送った。 |
| 7・8　生成・リンク・差替え | 本体ありCの原版・別の書き方の両方で厳格C17を実行し、同じ値・同じ要約JSONを得た。本体なし入口からの生成・リンク・差替えは未確認。 |

A/Bの現在の判定は、Aの解放のみ受理、Aの定数分岐後の長さは `SPAN-ELEMENT-BOUNDS`。Bは解放のみと共通範囲の読取りを受理し、成功腕の長さと範囲外の負例を拒否した。公開監査のB共通範囲は本体を使用。MはAの定数分岐とBの成功腕を本体ありの版内と裁定した。今回の出力で分かったのは、所有者と長さ・効果の相関を表す項目が不足していること。表現できないことの一般的な証明は得ていない。Cは複数の別参照への書込みを切り出した小対照で、双方向リストの全不変条件やptrによるA/Bは未測定。

再現は `NEWLANGC --audit-summaries INPUT.nl`、`python3 export-record.py TRACE.jsonl FUNCTION RECORD.json`、Cは `bash run-isolated.sh`。Cの本体付きnativeは `NEWLANGC --emit-c17-to OUT.c INPUT.nl` と `gcc-14 -std=c17 -Wall -Wextra -Werror -pedantic -O2 OUT.c -o OUT` で再現できる。
