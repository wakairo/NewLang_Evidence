# 第31回 #2652 修正版Fの復元

GCC 14.2、CMake 3.31、Python 3、GNU ld、Clang 19.1.7と同版のASanランタイムを使用した。必要に応じて `CMAKE` と `CLANG` に絶対パスを指定する。Debian trixieのClangを隔離展開する際は同版の `clang-19`、`libclang-cpp19`、`libclang-common-19-dev`、`libclang-rt-19-dev` を使い、展開先の `usr/lib/x86_64-linux-gnu` を `LD_LIBRARY_PATH` に載せる。

```sh
git init f31-2652-fix
git -C f31-2652-fix remote add origin https://github.com/wakairo/NewLang_Evidence.git
git -C f31-2652-fix fetch --no-tags --depth=1 origin refs/heads/archive/f2557-cycle31-2652-fix
git -C f31-2652-fix checkout --detach FETCH_HEAD
cd f31-2652-fix
git init /tmp/f31-f-prior
git -C /tmp/f31-f-prior remote add origin https://github.com/wakairo/NewLang_Evidence.git
git -C /tmp/f31-f-prior fetch --no-tags --depth=1 origin f27f58167eafe85805a4d685bd2348f88dbed885
git -C /tmp/f31-f-prior checkout --detach FETCH_HEAD
bash tools/build.sh /tmp/f31-fix-build
FULL_PUBLIC=1 bash tools/replay.sh /tmp/f31-fix-build /tmp/f31-f-prior /tmp/f31-fix-replay
```

公開入力・期待・確保失敗のトレーサは前回の固定F証跡を使用する。 `FULL_PUBLIC=1` で公開104本と既存下限3054本も照合。原ログは `results/raw-logs.tar.gz` に保全した。 [前回F証跡](https://github.com/wakairo/NewLang_Evidence/tree/f27f58167eafe85805a4d685bd2348f88dbed885)
