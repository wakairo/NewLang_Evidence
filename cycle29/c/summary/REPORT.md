# 第29回 条件付き所有者の事後状態

固定main `4b8cfdd806ef7efa5b803a83b4ad0ef4301286eb`、GCC 14.2 frontend Release。公開原本の本体あり検査では、伸長結果を直和に分ける `sum` と、使用直前に長さを確かめる `guard_len` が受理。元の `bool` 結果を使う `orig`、`inline_no_function`、既知条件で選ぶ `A2inline`、誤った腕で読む `BAD_sum` は `SPAN-ELEMENT-BOUNDS`。 `sum` の厳格C17とnativeは成功、`BAD_sum` の名前付きC17は診断し既存出力を保全。 [公開原本](https://github.com/wakairo/NewLang_Evidence/tree/45c29210b3bdbb4a26c28ecf65a1e7def3fd87eb/advisor-probes/compiler-4b8cfdd8/growable)

試験の要約生成は、通常CHECKが通った小さな定義の構文を制限し、二つの到達結果にそれぞれ成功条件、元／新規の由来、実引数に相対化した長さ、元の終了、返した所有者の終了責務を保存する。既存の `--audit-summaries` はこの相関を出力しない。今回のJSONは専用の試作器が導出した525 bytes。読み込み側は呼出し元のHeapArrayの長さと実引数を当てはめ、各腕の要素アクセスと終了責務を検査する。コンテナには読み込み器、固定JSON、二つの呼出し元だけを置き、ネットワークを切った。実際に成功腕の添字6は受理し、失敗腕の添字6は長さ4のため拒否した。既存の通常コンパイラに保存要約を読む入口は追加していない。

9回の別プロセス壁時計の中央値は通常の本体ありCHECK 3.572ms、専用の読み込みCHECK 72.690ms。Python起動を含み、解析器の速度比には使わない。通常本体でまだ受理できないA2/B4、ptr、双方向リスト、要約によるC17生成とリンクは未検証。

再現するには `python3 subset-summary.py generate NEWLANGC inputs/producer.nl results/grow.json`、`bash isolated.sh`、`python3 measure.py NEWLANGC` の順に実行する。

通常の本体ありC17に確保失敗を注入した。両方成功では4と8 bytesを確保し旧、新の順に解放。最初の失敗では解放なし。2回目の失敗では元の4 bytesだけを一度解放した。 `bash native.sh NEWLANGC` で復元。 [実行列](results/native.tsv)
