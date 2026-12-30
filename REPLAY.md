# 第27回 Track F #2557 の再現

固定SHA・tree・親は revisions.tsv、事前期待は groups/*/oracle.json。対照と原本は同じ入力を各組の比較元・候補に渡す。GCC 14.2.0、CMake 3.31.10、Python 3、GNU ldを使う。作業ディレクトリは独立した新規領域を指定する。

```sh
./tools/build-fixed.sh ./fixed-compiler
./tools/replay.sh ./fixed-compiler ./replayed
```

CMakeを別の場所に置く場合は `CMAKE` に実行ファイルの絶対パスを指定する。build-fixed.shは固定SHAのtreeと親を照合し、各treeを展開してRelease frontend-onlyを作る。replay.shはEvidenceのハッシュ、両入口の終了値・診断、出力保全、生成Cハッシュ、nativeの解放順と実行終了を照合する。含まれるholding試験は候補ごとに実行する。

`raw-logs.tar.gz` に最終実測とmultiの初回ラッパー失敗の原ログを含む。allocのカンマ区切り番号は同一実行中に失敗させる箇所。ソースのassertと、malloc／freeの実番号で値と解放の両方を照合する。最終行列の `match` は事前期待との一致。直接MATCHの混在退出の精度拒否は観測どおり保存した。
