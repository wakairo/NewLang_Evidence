# 証跡の取得と復元

```sh
git init f27-mixed-match
git -C f27-mixed-match remote add origin https://github.com/wakairo/NewLang_Evidence.git
git -C f27-mixed-match fetch --no-tags --depth=1 origin refs/heads/archive/f2557-cycle27-mixed-match
git -C f27-mixed-match checkout --detach FETCH_HEAD
cd f27-mixed-match
sha256sum -c INPUTS.sha256
sha256sum -c MANIFEST.sha256
gzip -t results/*.gz
```

GCC 14とCMake 3.31系を用意して実行する。CMakeが別の場所にある場合は `CMAKE` に絶対パスを指定する。

```sh
bash tools/build-fixed.sh /tmp/f27-mixed-built
bash tools/replay.sh /tmp/f27-mixed-built /tmp/f27-mixed-replay
```

`identity.tsv` のSHA・tree・直接親、旧統合の祖先関係、production・テスト・corpusの一致を確認し、それぞれビルドする。 `tools/replay.sh` は各入口、先頭診断、生成CのSHA-256、出力保全、厳格C17とsanitizerの実行トレースを比較する。実行時間と絶対パスは別取得では変わり得る。

`groups/` は初回の凍結、`followup/` は同じ対照の表記と束縛の修正、`targeted/` は変更箇所を目的のReturnに限定した責務負例。規範裁定に添付された入力とF先行版の元ソースは `tools/freeze.py` で同一性を確認した。 `results/raw-logs.tar.gz` はstdout/stderr、ビルド、比較差分、holding、C17読取り箇所を収録。 `results/generated-c17.tar.gz` は受理した入力の未変更の出力Cを含む。
