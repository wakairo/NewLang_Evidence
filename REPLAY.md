# 第31回 #2656 最終HEADの独立Fを復元

GCC 14.2、CMake 3.31、Python 3、GNU ld、Clang 19.1.7を使用。必要に応じて `CMAKE` と `CLANG` に実行ファイルを指定する。Debian trixieでClangを隔離配置する場合は `clang-19`、`libclang-cpp19`、`libclang-common-19-dev`、`libclang-rt-19-dev` を同じ版で展開し、展開先の `usr/lib/x86_64-linux-gnu` を `LD_LIBRARY_PATH` に追加する。

```sh
git init f31-2656-final
git -C f31-2656-final remote add origin https://github.com/wakairo/NewLang_Evidence.git
git -C f31-2656-final fetch --no-tags --depth=1 origin refs/heads/archive/f2557-cycle31-2656-final
git -C f31-2656-final checkout --detach FETCH_HEAD
cd f31-2656-final
git init /tmp/f31-final-prior
git -C /tmp/f31-final-prior remote add origin https://github.com/wakairo/NewLang_Evidence.git
git -C /tmp/f31-final-prior fetch --no-tags --depth=1 origin f27f58167eafe85805a4d685bd2348f88dbed885
git -C /tmp/f31-final-prior checkout --detach FETCH_HEAD
CHECKER_ASAN=1 bash tools/build.sh /tmp/f31-final-build
CHECKER_ASAN=1 FULL_PUBLIC=1 bash tools/replay.sh /tmp/f31-final-build /tmp/f31-final-prior /tmp/f31-final-replay
```

`inputs` の計画は実行前に固定した。 `prepare.py` は前回のF固定対照と、公開Pの6原本・公開Cの値別4本、最終テストのswap例を取り込む。計装版は公開Pパッチと `owner-observer.py` を専用コピーにだけ適用する。`measure-paths.py` は無変更版と観測版を照合した後、計装専用オプションで片側の一時C17の戻り値1行を変え、比較拒否と出力保全を確認する。 [前回F証跡](https://github.com/wakairo/NewLang_Evidence/tree/cf09a253bd24e0c21e63ca614ee5cd1ecae06dcb) · [Pの公開原本](https://github.com/wakairo/NewLang_Evidence/tree/8ae69817584a15cea88d59eed6ccd29eaf555631/cycle31/p-2655-finite) · [Cの公開原本](https://github.com/wakairo/NewLang_Evidence/tree/de740a4a47d22ef57cad38bc2d24aad020d4dada/cycle31/c/ledger/candidate-9bc408e)
