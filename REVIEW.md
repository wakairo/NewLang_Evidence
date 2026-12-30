# 第27回 Track F 最終審査

判定は、09、14、ループReturnの防御追加、および #2646 の指定統合版について、RELEASEの審査範囲で採用可。片腕だけReturnする直接MATCHの既報保留は継続する。 [第27回最終RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8211030221)

## 固定版と条件

完全SHA・tree・親は [identity.tsv](identity.tsv)。統合候補の直接の親は `c2be9172ce469a3e22855e6a0711dd3617c5741d`、`557e84431a1cc651b0e451183433fa53c7e5d4ed`。RELEASEで比較指定されたmain `c7881021ab61c7154c15f9a3f8b850da4ad28a8e` は統合候補の第一親鎖上にある。統合版の `src/`、`include/`、`tests/`、`ci/` は `557e8443` と一致し、差分は文書とworkflowの7ファイル。独立ビルドした両版のnewlangcのSHA-256も一致した。 `CURRENT_SPEC`、Pank Minus 0.7規範とerrataのblobはmain比較で同一。普通のcarrierは§16.3.7、貸出は§13.8、通常IF/Returnは§18.1e、owner入りsumは§26.26a、同じaffine packageの移転と退出は§27を照合した。 [規範のblob](specification.tsv)

独立F Cloud、GCC 14.2、CMake 3.31.10、Release frontend-only、6版をそれぞれ固定木からビルド。両入口は普通の `--check` と名前付き `--emit-c17-to`。実行はGCC 14の厳格C17をO0/O2でビルドし、通常実行とASan+UBSanで、公開assertと実malloc/calloc/freeの順序を照合した。負例は既存の名前付き出力のバイト列・inode・mtime、および出力先がない時にファイルが作られないことを確認。各実行のコマンド・終了値・先頭診断・時間・トレースを記録した。

## 個別差分

- **09、76557d36**。公開09と独立の外側read loan付き入力は親で `P13-JOIN-PRECISION`、候補で両入口0。外側の値229を子の呼出し前後で照合した。確保のない分岐、途中の実OOM、元の確保成功と一度の解放を識別し、外側の解放が最後に残ることを7 fault設定で確認。別非所有tagは両版 `P13-JOIN-PRECISION`、owner破棄は候補 `P5-SCOPE-OBLIGATION`。外側所有者・貸出の正例と命名出力保存を確認した。freshなownerを運ぶ公開09のtagは、条件付きsum自身の非所有tagと照合され、枝をまたいで別のpayload事実を採らないことをコードで確認。
- **14、c5548368**。公開14と独立のruntime bool・実引数 `(bool, Cabinet, u8)`・空actualの入力は親で拒否、候補で両入口0。候補で真は元のA2を返して次のA3の終了後にF2、偽はA2を関数内で終了してからA3。bool試行とactualのOOMを個別・同時に入れ、8設定すべてがassertと一致。引数順の違い、返り値の二重終了、元の責務の破棄はそれぞれ P3-TYPE-MISMATCH、P3-USE-AFTER-CONSUME、P6-AVAILABILITY-JOIN で拒否し、出力を保全した。定義の元の責務と、実callで知っている有無ごとの元の権限を別に判定する。初回試料はassertの式の制約に先に当たり、呼出しをletに移した正負の追加試料で当該判定を通るようにした。
- **ループ、557e8443**。実boolにより `continue → ループ内Return` と `continue → break → 通常結果` を分け、どちらでも元のactualを同じIDの解放で一度終え、空actualとOOMも確認。通常の早期Returnを共存させた対照、08/16、既存ループbank（周回、break、return、外側loan）、holdingも両親比較で維持。ループ出口で元の責務を捨てると `P5-SCOPE-OBLIGATION`、終了済みの値を返すと `P3-USE-AFTER-CONSUME`、別のownerへの差替えは `P14-LOOP-PRECISION`。ソース上では `custody_outcome_exits` が通常Returnと `loop_returns` の到達辺を同じ元の責務に対して検査し、 `join_custody_returns` はループReturnを含むと早期確保の専用合流を使わない。ループReturnで片側が元ownerを返し他方が終端して空を返す追加形は、両版が `P13-JOIN-PRECISION`。新しい個別判定が最初の拒否になる負例は得られていない。初回の早期確保混在形も両版 `P14-LOOP-PRECISION`。

## 固定統合候補

- 台帳5項目の原本6本とMの対照7本を両入口で確認。旧CHECK成功/C17拒否の原本は基線の `0/3`（`P13-JOIN-PRECISION`）から候補の `0/0`。元原本は先頭確保だけ失敗するとO0/O2ともassert停止した。非所有側は9を返すのに原本のassertが83に固定されている。M訂正版は失敗なし・単独失敗・複数失敗の8設定でassert・alloc/freeが一致した。通常実行、ASan+UBSanとも同じ。台帳外の対照だった旧分離版も両版で通過。
- advisor固定18組は原本のGit blobとM採取版のバイト列を照合。ptr 18/18、仕様対象内HeapArray 17/17が両入口と厳格実行を通過。HeapArray 15は仕様§26.26aでDeferred、両版 `HEAP-ARRAY-TARGET`。双方90–92の6本はすべて拒否、出力保全。3本のownerの交換と終了順、外側の別ownerと貸出、14のruntimeおよびループ結果を候補で再確認した。
- 初回と追加の統合実行で、計366回ずつの通常およびASan+UBSan native観測（O0/O2の各fault設定を個別に数えた）が期待値に一致。出力は [結果表](results/matrix.tsv)。計測の初回期待との差はassert式の試料制約、上述のループ精度境界であり、生の初回結果を保持。
- 片腕だけReturnする直接MATCHは両入口で `CUSTODY-MATCH-CONTINUATION` の既報保留。HeapArray 15とループReturn混在の追加精度境界も範囲を限定する。LLVM/full、リモートCI、未掲載試料、全てのループ結果形の一般化は今回の判定範囲外。

[原ログ](results/raw-logs.tar.gz) · [通常C17生成物](results/generated-c17.tar.gz) · [復元手順](REPLAY.md)
