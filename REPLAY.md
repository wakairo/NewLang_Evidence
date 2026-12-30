# 第30回 #2270 固定実mainの復元

```sh
git init f30-publication
git -C f30-publication remote add origin https://github.com/wakairo/NewLang_Evidence.git
git -C f30-publication fetch --no-tags --depth=1 origin refs/heads/archive/f2270-cycle30-publication
git -C f30-publication checkout --detach FETCH_HEAD
cd f30-publication
sha256sum -c INPUTS.sha256
sha256sum -c MANIFEST.sha256
gzip -t results/*.gz
bash tools/build-fixed.sh /tmp/f30-carrier-build
bash tools/replay.sh /tmp/f30-carrier-build /tmp/f30-carrier-replay
```

GCC 14／CMake 3.31系を使用し、必要なら `CMAKE` に絶対パスを指定する。固定mainの通常版と観測用コピーを別ビルドし、記録の対照と通常版の結果を比較する。ログで時刻・パスだけが異なる場合は比較から外す。通常C17の実行にはGNU ldのwrapを使う。入力は先行Fとmainのp2199公開試験、読取り器は先行Fの公開追試から取得した。 [先行Fアーカイブ](https://github.com/wakairo/NewLang_Evidence/tree/b75383a1e87685b9a0b3ad5bcb92357528bd5d83)
