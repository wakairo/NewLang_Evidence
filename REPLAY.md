# 第29回 #2270 最終HEAD追試の復元

```sh
git init f29-final-carrier
git -C f29-final-carrier remote add origin https://github.com/wakairo/NewLang_Evidence.git
git -C f29-final-carrier fetch --no-tags --depth=1 origin refs/heads/archive/f2270-cycle29-final-2650
git -C f29-final-carrier checkout --detach FETCH_HEAD
cd f29-final-carrier
sha256sum -c INPUTS.sha256
sha256sum -c MANIFEST.sha256
gzip -t results/*.gz
bash tools/build-fixed.sh /tmp/f29-final-carrier-build
bash tools/replay.sh /tmp/f29-final-carrier-build /tmp/f29-final-carrier-replay
```

GCC 14／CMake 3.31系を利用し、必要に応じて `CMAKE` に絶対パスを指定する。固定SHAとtreeから通常版と試験専用読取り版を別にビルドする。モードごとの診断・出力ハッシュ・拒否時のnamed保全と実許可を比較し、通常版の厳格C17実行と公開履歴も比較する。 `trace-and-controls.py` と固定入力は先行Fの公開証拠から取得し、今回の投影読取りは `observe-final-loop.py` に固定した。今回足した入力は最終#2650審査の公開原本と2つの独立対照。 [先行F証拠](https://github.com/wakairo/NewLang_Evidence/tree/397c4b2eaedf741ea6aaf4284a57af7ef7ae7bec) · [今回の採否証拠](https://github.com/wakairo/NewLang_Evidence/tree/a6631fadcd690bbb0c79d87e34859a65f9c2921b)
