# 第29回 #2270 証跡の復元

```sh
git init f29-carrier
git -C f29-carrier remote add origin https://github.com/wakairo/NewLang_Evidence.git
git -C f29-carrier fetch --no-tags --depth=1 origin refs/heads/archive/f2270-cycle29-carrier
git -C f29-carrier checkout --detach FETCH_HEAD
cd f29-carrier
sha256sum -c MANIFEST.sha256
sha256sum -c INPUTS.sha256
gzip -t results/*.gz
bash tools/build-fixed.sh /tmp/f29-carrier-build
bash tools/replay.sh /tmp/f29-carrier-build /tmp/f29-carrier-replay
```

GCC 14／CMake 3.31系を利用する。 `CMAKE` には必要に応じて別の絶対パスを指定できる。無改変版の生成Cと診断を比較する読取りを行う。試験用コピーで動かす省略と反対腕の対照は正本と分離した。テスト用モードの終了値、先頭診断、拒否出力保全、生成Cの同一性を正本の測定と比較する。読取りログの照合では時刻と作業パスを除く。

従来の固定18本と公開後の履歴読取り器は第28回Fから復元。新しい枝例は固定mainの `tests/p2199/fixtures/` の公開6本に加え、そこから固定した同じownerの対照とtyped receiver追加の対照を使用した。生成手順は `tools/prepare-cases.py` と `tools/prepare-owner-entry.py`。 [先行Fの入力と観測器](https://github.com/wakairo/NewLang_Evidence/tree/8823e93d2e009ce5c4a4df50ecb07847d7b874ae) · [公開テスト](https://github.com/wakairo/NewLang_Compiler/tree/4b8cfdd806ef7efa5b803a83b4ad0ef4301286eb/tests/p2199/fixtures)
