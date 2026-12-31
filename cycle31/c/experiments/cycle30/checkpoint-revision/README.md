# 第30回 チェックポイント変更の反復試験

[事前の実験案内](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8221194063) から実際に2ラウンドを実行した。Cは第1ラウンドで達成、Pankは第2ラウンドで達成。合計3要求・$0.07719400。両最終版は厳格C17とASan・UBSanの各構成で公開121/121・封印2,092/2,092、独立レビュー5/5。候補ごとの費用、停止と観測は [最終集計](evaluation/final-summary.json) にある。

オーナーの返却物は [第1ラウンド](records/pank-v30-checkpoint-revision-round1.tar.gz) と [第2ラウンド](records/pank-v30-checkpoint-revision-round2.tar.gz)。封印試験の [原本](kit/cases.json) は実験終了後に公開し、[事前ハッシュ](kit/HOLDOUT.sha256)に一致する。

機械判定は [固定キット c958c1d](https://github.com/wakairo/NewLang_Evidence/tree/c958c1d4fa9eaa5ff156ebd1718386eec184e48a/v2568/audit30/checkpoint-revision) の `machine.py` を、そのGit checkout内で使う。上位の同時期の比較スクリプトを参照するため、単独のファイルコピーでの実行を前提としない。候補・封印入力にはこの記録にある `evaluation/index.c`、`evaluation/index.nl`、`kit/cases.json` を絶対パスで渡し、`--partition holdout --holdout-suite` を指定する。Pankの `--compiler` は `e165edcdaee105632f821ff88d74baec78dddc5b` で用いたfrontend。公開観測を再現するときは `--partition feedback` を指定する。いずれも認証や課金は不要。
