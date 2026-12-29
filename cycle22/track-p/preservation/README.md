# 第22回 #2596 の候補履歴の保全

公開基点 `fb131b48afbc9c6a2be9b7e0b4d6024c307fbc79` には Compiler リモートから到達できる。`ae11dbd8` と `fd94401` は完全SHAでの取得時に `not our ref` となった。取得結果は `compiler-remote.tsv` と `compiler-fetch.log` に記録した。

`candidates.bundle` は公開基点を前提に、採用保留の2候補とその直前の2コミットを、元のオブジェクトのまま収録する。対応するコミット、ツリー、親は `commits.tsv` にある。復元に使うローカル参照名は任意。

`source-site.patch.gz` は `3e9de5a0ef8469c0eeea70389ab329271b9737f1` に適用する標準上限の試作。明示的な要約前提で停止した呼び出し位置だけを新しい定義試行で実体検査する。計測時の出力追加は `source-site-trace-delta.patch.gz` をその試作に重ねる。各状態のツリーは `source-site-trees.tsv` にある。どちらも保持値上限は4,096。

新規の Compiler クローンで公開基点を取得し、保存物をチェックアウトした Evidence から bundle を読み込む。

```sh
package="$PWD"
sha256sum -c SHA256SUMS
git clone --no-checkout --depth=1 --no-tags https://github.com/wakairo/NewLang_Compiler.git compiler-restore
git -C compiler-restore fetch --no-tags --depth=1 origin fb131b48afbc9c6a2be9b7e0b4d6024c307fbc79
git -C compiler-restore bundle verify "$package/candidates.bundle"
git -C compiler-restore fetch "$package/candidates.bundle" \
  refs/heads/cycle22/p-singleton:refs/preserved/cycle22/ae11 \
  refs/heads/cycle22/p-evaluated-singleton:refs/preserved/cycle22/fd944
git -C compiler-restore rev-parse refs/preserved/cycle22/ae11 refs/preserved/cycle22/ae11^{tree}
git -C compiler-restore rev-parse refs/preserved/cycle22/fd944 refs/preserved/cycle22/fd944^{tree}
```

試作を復元するには空の作業用 index へ基点コミットを `git read-tree` で読み込み、展開した2パッチを順に `git apply --cached` で適用し、それぞれ `git write-tree` の結果を照合する。 [第22回の計測結果](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8173074280)
