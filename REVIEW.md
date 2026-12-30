# 第28回 Track F #2648 の独立審査

**固定候補を旧§18.1cの指定範囲で採用可。** 既知の空値の非到達owner腕から通常helperを呼ぶ公開正例は、基線の内部エラーから両入口の受理へ変わった。 [C RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8213723123)

| 版 | SHA | tree |
| --- | --- | --- |
| 指定main基線 | `0a4864c91a5b9d7176f55df9ffaa9de554be9e1d` | `d07f6bfa9ef59556487807dc7ac5a3ab8f6f06a4` |
| #2648固定HEAD | `a7dc21b74e6f49f0b452017469c533a5fdce7d38` | `0b80675c92e33c3c2cef3034d5e9dbd7f01767b2` |

候補の直接親 `fe78b47aac59bafdcf5bd976ad787e3b260da8ca` は指定mainの子。固定仕様とerrataは同じ。現行Pank Minus 0.7 §§16.3.7、18.1a–c、26.26aに沿い、仮のpayloadで通常の型・所有責務を検査できることと、到達する実payloadからのみ実権限を得ることを照合。 [コミットと直接親](identity.tsv) · [仕様のblob](specification.tsv)

- 固定公開6本のうちptr u1/u2は親で両入口 `P3-INTERNAL`、候補で両入口0。空時は実確保なし。入り得る腕で同じ実ownerを渡すu3は、成功で `A1:1 F1`、OOMで `N1:1`。HeapArray 3本は両版とも成功し、u3だけが `A1:4x1 F1` または `N1:4x1`。独立の直分解は両版とも成功、入れ子の通常helperは候補で成功。CHECK/C17に差はない。
- 非到達腕でも誤型 `P3-TYPE-MISMATCH`、未終了のptr/HeapArray owner `P5-SCOPE-OBLIGATION`、二重処理 `P3-USE-AFTER-CONSUME`。外から支配する別のDomainを仮のrootに使うと両版で `P8-RELATIVE-DOMAIN`。外側の実ownerを保持した正例では、元の値73と一度の実解放を維持。非到達腕で0を書いても元の3で21/3を計算した。逆に非到達腕だけが3を書き、到達側が0の負例は、候補で後段の `INTEGER-DIVISOR-ZERO` に到達。事前期待は汎用の算術精度診断であり、実測は確定したゼロ除算だった。
- 通常ビルドを変更せず別の読取りプログラムをリンク。受理時に公開custodyの整合性を照合し、既知Vacantの公開MATCHにはその腕だけがあり、仮の `close_letter`／`finish` は公開call graphにないことを確認。外側実ownerの正例は実際の `close_letter` だけを保持した。到達側の対照にはhelper呼出しが存在。拒否時は登録の公開contextが復元され、公開artifactなし。H専用のorigin判定はこの所有者MATCHの観測条件に含めていない。
- 実装では非到達枝のparent/origin/callとpathsを切り、`nl_h_custody_attach(NULL, ...)` の私有ツリーで仮payloadを検査する。`nl_checked_destroy` は親の正常腕やexitに登録する前。生成Cと実行では非到達腕の呼出し・書込みが残らない。公開変更口の追加はない。

別F Cloud、GCC 14.2、CMake 3.31.10、Release frontend-only。通常CHECKと名前付きC17で基線7受理・10拒否、候補11受理・6拒否。厳格GCC C17 O0/O2の通常・ASan＋UBSanは候補各32/32。両版の同梱holdingは終了0。拒否全件で既存出力の内容・inode・mtimeおよび出力先未作成を確認した。LLVM、全CTest、公開最小例以外の署名制約一般、非公開R試料は審査範囲外。 [行別結果](results/matrix.tsv) · [生ログ](results/raw-logs.tar.gz) · [再現手順](REPLAY.md)
