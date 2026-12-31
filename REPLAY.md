# 第31回 #2656 独立Fの復元

GCC 14.2、CMake 3.31、Python 3、GNU ld、Clang 19.1.7を使用した。必要に応じて `CMAKE`・`CLANG` を設定する。Clangを隔離展開する場合はDebian trixieの同一版の `clang-19`、`libclang-cpp19`、`libclang-common-19-dev`、`libclang-rt-19-dev` を使い、展開先の `usr/lib/x86_64-linux-gnu` を `LD_LIBRARY_PATH` に指定する。

```sh
git init f31-2656-evidence
git -C f31-2656-evidence remote add origin https://github.com/wakairo/NewLang_Evidence.git
git -C f31-2656-evidence fetch --no-tags --depth=1 origin refs/heads/archive/f2557-cycle31-2656
git -C f31-2656-evidence checkout --detach FETCH_HEAD
cd f31-2656-evidence
git init /tmp/f31-2656-prior
git -C /tmp/f31-2656-prior remote add origin https://github.com/wakairo/NewLang_Evidence.git
git -C /tmp/f31-2656-prior fetch --no-tags --depth=1 origin f27f58167eafe85805a4d685bd2348f88dbed885
git -C /tmp/f31-2656-prior checkout --detach FETCH_HEAD
bash tools/build.sh /tmp/f31-2656-build
FULL_PUBLIC=1 bash tools/replay.sh /tmp/f31-2656-build /tmp/f31-2656-prior /tmp/f31-2656-replay
```

`inputs` と `INPUTS.sha256` は実行前に固定した。 `tools/derive.py` が使った各原本は、planの `2653/` が公開台帳、`m/` がM裁定の原本、`p/` がPの公開原本を指す。読取り用ビルドは一時候補のC17を比較の直前で複写する。無変更版と読取り版の出口・診断・公開バイトを同じ入力で照合する。 `FULL_PUBLIC=1` は前回公開104本、通常CLI下限、Clang holdingも再実行する。原ログには無変更版の計測、生成C、読取り用の一時候補を収録した。 [公開台帳](https://github.com/wakairo/NewLang_Evidence/tree/4d86f5ced0c9450e30719e5d4ca533d3e6de540e/cycle31/c/ledger/owner-field-length) · [Mの公開原本](https://github.com/wakairo/NewLang_Evidence/tree/d8fa861fe9a8f78505463e8db7cf65c7c7204c3a/cycle31_m/continuation) · [Pの公開原本](https://github.com/wakairo/NewLang_Evidence/tree/a820766f82c217cba83f75e0937c04574dcaeb37/cycle31/p-2654)

コンパイラ自体のASan測定は、上の復元ビルドの `sources/head` をClang 19.1.7で、同じRelease・frontend-onlyと `-DNEWLANG_SANITIZER=address` を使って別ビルドする。 `bash tools/checker-asan.sh /absolute/path/to/newlangc /tmp/f31-2656-asan-replay` の出力を `results/checker-asan.tsv` と照合する。
