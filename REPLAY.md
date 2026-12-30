# 第29回 #2650 最終審査の証跡復元

```sh
git init f29-final
git -C f29-final remote add origin https://github.com/wakairo/NewLang_Evidence.git
git -C f29-final fetch --no-tags --depth=1 origin refs/heads/archive/f2557-cycle29-final-2650
git -C f29-final checkout --detach FETCH_HEAD
cd f29-final
sha256sum -c INPUTS.sha256
sha256sum -c MANIFEST.sha256
gzip -t results/*.gz
bash tools/build-fixed.sh /tmp/f29-final-build
bash tools/replay.sh /tmp/f29-final-replay
```

GCC 14／CMake 3.31系を使用する。必要なら `CMAKE` に別の絶対パスを指定できる。規範、固定SHA・tree・直接親と祖先を照合し、3版を独立にビルドする。時刻・絶対パスを除き、入口と先頭診断、拒否時の出力保全、生成C、厳格C17・sanitizer実行の一致を確認する。 `previous-oracle.json` は#2649の凍結期待。 `groups/oracle.json` では最終HEADの `h06` と `h17` の要件を追加し、 `extras/` にCopy積と独立対照を固定した。
