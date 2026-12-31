# 第31回 #2652 独立Fの復元

GCC 14.2、CMake 3.31、Python 3、GNU ld、Clang 19.1.7を使用した。必要に応じて `CMAKE` と `CLANG` にパスを指定する。Clangをローカル展開する場合はDebian trixieの同版の `clang-19`、`libclang-common-19-dev`、`libclang-cpp19` を使い、展開先の `usr/lib/x86_64-linux-gnu` を `LD_LIBRARY_PATH` に加える。

```sh
git init f31-2652-evidence
git -C f31-2652-evidence remote add origin https://github.com/wakairo/NewLang_Evidence.git
git -C f31-2652-evidence fetch --no-tags --depth=1 origin refs/heads/archive/f2557-cycle31-2652
git -C f31-2652-evidence checkout --detach FETCH_HEAD
cd f31-2652-evidence
sha256sum -c MANIFEST.sha256
gzip -t results/raw-logs.tar.gz
bash tools/build.sh /tmp/f31-2652-build
FULL_PUBLIC=1 bash tools/replay.sh /tmp/f31-2652-build /tmp/f31-2652-replay
```

`tools/replay.sh` は最初にholdingのClang失敗、次に固定F対照を再実行する。`FULL_PUBLIC=1` は公開104本と既存下限3054本を追加する。`inputs/taken-conditional-trial.pank` は固定基線の `tests/p2557/holding.py` が作る入力と一致する。アーカイブは両版の生成Cと計測の標準出力・標準エラー、最初の実装差分の再現を収録する。 [公開原本の出典](https://github.com/wakairo/NewLang_Evidence/tree/0de5b3211d337cfe7bde315388e2d8793c223b55/advisor-probes/compiler-677dd17f) · [固定裁定](https://github.com/wakairo/NewLang_Evidence/tree/c65caa4dee0d6f9a0b3f9856b2ce097d9f26042b/cycle31_m)
