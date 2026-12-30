# 公開対照の再現

固定 `608e9dc2d49c54ebcb0364cfce885d2bd3e151ad` の `advisor-probes/compiler-c7881021/terra-scaling` から `hash.nl`、`scan.nl` と `drv.c` を取得し、`upstream.sha256` で確認する。Compilerは `c7881021ab61c7154c15f9a3f8b850da4ad28a8e` をGCC 14.2のfrontend-only Releaseで用意する。

各入力で `newlangc --check hash.nl`、`newlangc --contracts=check --emit-c-library hash-gen hash.nl`（scanも同じように実行）。元の再現欄は例えば `gcc-14 -std=c17 -O2 -finstrument-functions hash-gen.c drv.c -o hash-native` の結果。C対照の探索切替えは `-DSCAN=0`（hash）または `-DSCAN=1`（scan）。

比較用バイナリは両言語に `-std=c17 -O2 -fstack-clash-protection` を用い、`drv.c` を `compare-driver.c` に置き換える。計装実行には双方に `-DCOUNT_FUNCTIONS -finstrument-functions -fno-inline -fno-ipa-cp -fno-ipa-sra -fno-pie -no-pie` を追加する。その版では、`nm --defined-only` で得たlookupとpath照合関数の16進アドレスをその順で引数に渡す。Cは `find_place`／`path_is`、今回の固定CompilerのPank出力は `nl_fn_16`／`nl_fn_22`。計時では計装オプションとアドレス引数を外す。動作は共通driverが入力ごとのpath数で確認する。
