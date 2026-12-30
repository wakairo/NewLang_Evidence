# 証跡の復元

```sh
git init f28-owner-case
git -C f28-owner-case remote add origin https://github.com/wakairo/NewLang_Evidence.git
git -C f28-owner-case fetch --no-tags --depth=1 origin refs/heads/archive/f2557-cycle28-unentered-owner
git -C f28-owner-case checkout --detach FETCH_HEAD
cd f28-owner-case
sha256sum -c MANIFEST.sha256
sha256sum -c INPUTS.sha256
gzip -t results/*.gz
bash tools/build-fixed.sh /tmp/f28-unentered-builds
bash tools/replay.sh /tmp/f28-unentered-builds /tmp/f28-unentered-replay
```

GCC 14とCMake 3.31系を使用する。CMakeが別の場所にある場合は `CMAKE` に絶対パスを指定する。親とSHA・treeを確かめ、各入口の終了値と先頭診断、既存／未作成出力の保全、生成CのSHA-256、通常・sanitizerの実行トレースを比較する。読取りプログラムは通常コンパイラのライブラリをリンクする。配布したハッシュにはソース、観測器、測定ファイルと生ログを含む。
