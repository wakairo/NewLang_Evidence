# 第27回 Track F #2557 追加5差分の再現

固定SHA・tree・親の照合は identity.tsv。GCC 14.2.0、CMake 3.31.10、Python 3 と GNU ld で、固定Evidenceを別に取得して実行する。

```sh
./tools/build-fixed.sh ./fixed-compiler
./tools/replay.sh ./fixed-compiler ./replayed
```

CMakeを別途入れた場合は `CMAKE` にその絶対パスを指定する。replay.shはファイルのハッシュ、チェック／生成の終了コードと先頭診断、指定先の保全、生成Cのハッシュ、厳格C17の実行列、保持した正規テストを照合する。比較元に既知の入口差がある対照では、両入口の値を配列で指定した。食い違いの原本にはtraceを指定せず、入口だけを測る。OOM注入は実際の確保順に番号を割り当て、カンマで複数個を指定できる。
