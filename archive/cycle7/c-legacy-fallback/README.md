# 通常unitの旧C17 fallback 出力を止めた比較

対照は [統合候補 #2471](https://github.com/wakairo/NewLang_Compiler/pull/2471) の `9a483d431f39f4a5675724f19b1f47f875be832e`、tree `00b323a063e6bbb7e70a0659cbdf1a2ed89ff0a3`。比較版は同じ親からの `be7bfd6de50f42b5490d6034b607d7ad92fff74a`、tree `0ff2a4314d664273b46610410666fcff722b64a7`。CLIの普通unit向け `nl_checked_c_node` が成功した場合の書き出しを止め、未対応終了を返した。チェックや個別契約の入口に変更はない。比較版の差分は `ordinary-fallback-output-only.patch`。

[現存する固定台帳](https://github.com/wakairo/NewLang_Evidence/tree/664c808a9d84656e5e6293020bce83608b7eb42a/archive/cycle7/b-frozen-inputs) の4,000行のうち、原本のある3,837件を同じ順で検査した。両方とも GCC 14.2 Debug＋LLVM 23.1.3 でビルドし、同じGCC 14.2 `-std=c17 -pedantic-errors -O0` とworker 2で測った。拒否期待1,199件はすべてCHECK exit 3、目的診断187件、誤受理0。正例805件が実行exit 0で、ソース中のassert 1,062個を含む。正例805件の生成Cの全ハッシュ、3,837件のCHECK結果と先頭診断、非空ログ3,032本、20列4,000行が両モードで一致した。163行は生成器上限。結果TSVのSHA-256 `b9f4293053e32c64b06f36b849637a4a574d51a22135972d3cc6c9a53ef89c24` は、Pが復元確認済みの既存台帳と一致する。 [復元可能なTSV](https://github.com/wakairo/NewLang_Evidence/blob/cdc88040eaf3589049c05a39a692412580b1bcdc/cycle7/track-p/integrated-return-loop/b-frozen/results.tsv)

ローカル逐次計測の全体は旧出力あり47.61秒、出力停止49.62秒。CHECKプロセスの中央値は5.78→6.24 ms、C17生成は16.95→17.83 ms。worker内のプロセス経過時間と全体のwall時間を記録した。比較版も出力を捨てる直前まで旧経路の判定と生成を実行する。他の作業も同じマシンで動いていたため、実装を撤去した場合の速度はこの計測から確定できない。

撤去の可否は、Pが別に測定する既存の通常登録と公開heap/link試料の実値・解放・observerの結果を合わせて判定する。 [比較の範囲](https://github.com/wakairo/NewLang_Compiler/issues/2469#issuecomment-8013584129)
