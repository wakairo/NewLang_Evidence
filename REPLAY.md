# 第29回 #2649 証跡の復元

```sh
git init f29-two-owners
git -C f29-two-owners remote add origin https://github.com/wakairo/NewLang_Evidence.git
git -C f29-two-owners fetch --no-tags --depth=1 origin refs/heads/archive/f2557-cycle29-two-owners
git -C f29-two-owners checkout --detach FETCH_HEAD
cd f29-two-owners
sha256sum -c MANIFEST.sha256
sha256sum -c INPUTS.sha256
gzip -t results/*.gz
bash tools/build-fixed.sh /tmp/f29-two-owner-build
bash tools/replay.sh /tmp/f29-two-owner-build /tmp/f29-two-owner-replay
```

GCC 14／CMake 3.31系を使用する。 `CMAKE` でCMakeの別パスを指定できる。固定SHA・tree・親を照合して別々にビルドし、通常CHECK・名前付きC17の先頭診断、拒否出力の保全、生成Cハッシュ、通常とASan＋UBSan実行を検証する。時刻と絶対パスは一致比較から外す。
