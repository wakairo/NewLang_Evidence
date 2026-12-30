# 第30回 #2651 の独立Track F

**指定F範囲は採用可。** #2651 HEAD `3d4d65f584ccf6b8ac544f544421ad39faf4fd3b`、tree `0f08e1c4a8bc2ce56892aa6b72dbb6820a3b33f2`。比較実main `e165edcdaee105632f821ff88d74baec78dddc5b`、tree `4cba2dcd30eab2e2a7f44d022b791cfe0b58ed9c`。候補が整理コミット `6d2cc095a58e553cf76ab0ad4968c2a878b5c7a6` を祖先に含むことを確認した。参照仕様のblobは基線と候補で一致した。F専用Cloudにそれぞれの固定版を取得し、GCC 14.2.0・CMake 3.31.10・Release frontend-onlyでビルドした。 [#2557 RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8219770307) · [#2270 RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2270#issuecomment-8219775549)

## 公開例と既存下限

- 公開台帳38本とF派生4本。基線はCHECK 12受理、C17 9受理。固定候補は両入口28受理・14拒否。受理28本のCを厳格GCC O0/O2、Clang 19.1.7 O2、ASan＋UBSan O2でコンパイルし、通常および注入した確保失敗を含む実行は各49/49。拒否14本で既存先の内容・inode・更新時刻、未作成先の非生成を確認した。算術精度の既存 `a07` 拒否も `INTEGER-ARITHMETIC-PRECISION` で一致した。 [基線表](results/public-base.tsv) · [候補表](results/public-head.tsv)
- h07/m3/m4/h09/a10は名前付きC17まで受理。h07の非所有Rejectedタグは値11を保持して確保なし。m3/m4は各実payloadを移転して終了。h09左右で値5・6を区別し、左右選択で解放が `F2 F1` と `F1 F2`、a10は `F1 F2`。通常のCopy直和と単一owner終端はo1/o3、a05/a06およびholdingで値・終端を照合。候補の実引数を追う条件は、確保だけの既存関数の経路を保つ。taken-conditional-trialはGCC・Clang・サニタイザで通常と第1確保失敗指定の双方が確保0回、終了0だった。 [最終コミット差分](results/taken-regression.diff) · [実行原ログ](results/raw-logs.tar.gz)
- A2/B4は長い実ownerと条件・長さの対応を利用できた。固定の8負例は短い側、反対条件、無関係なBool、Boolの上書き、同じ真に複数長、ownerの置換、別結果のBool、短いsubspanを `SPAN-ELEMENT-BOUNDS` で拒否。Fの派生ではA2の割当長9/3と選択の逆転、B4で長い辺のBoolを反転した正例を実行し、長さ4のsubspanの添字4を両入口で拒否した。 [固定入力と期待](public/plan.json)
- 入れ子MATCHのi1/i2/i5とholdingの各退出を確認した。F派生ではループ後に88または99を返し、早期Returnでは値0を直接返す。通常、外側確保失敗、内側確保失敗の各経路で、GCCとClangの計18/18が期待と一致した。各Continue・Break・Returnで元ownerを終えない3本は両入口 `P5-SCOPE-OBLIGATION`、出力保全。 [退出表](results/exits-head.tsv)
- 通常CLIの既存下限は基線3047本と候補3054本で各版の `ci/minimum/corpus.tsv` と全一致。独立の `--check` でも共通3047本の終了と先頭診断は同一。追加7本はすべて受理。基線・候補ともp2199 owner view、p2557 compare・owner_continue・holdingのGCC CTest 4/4、Clangの厳格C17 holdingも成功した。 [CHECK比較](results/check-all-comparison) · [候補下限](results/lower-head.tsv)

## #2270 の判定

**存在記録だけに整理する差は採用可。** `CustodyParent.owner_if` は検査済みIFのIDを持つ。記録前のIF・腕範囲・再実行BLOCK・両腕の形の検査を維持し、保存していた腕番号と再実行BODY IDを削除した。`branch_exit_evidence` はIFのIDの一致で一般走査の二重集約を避ける。両腕の実元資源と責務を先に照合し、選んだ実腕で型・元資源・退出を再検査する。`owner_function_result` の実結果と選択した元の一致・退出集合を確認してからBODYを登録し、C17のworld入場と実辺の照合を維持する。 [整理差分](results/selection-record.diff) · [初回F判定](https://github.com/wakairo/NewLang_Compiler/issues/2270#issuecomment-8219377623)

- 基線Fの固定16本は基線・候補とも両入口10受理・6拒否。目的診断と拒否時の出力保全、生成C、通常nativeとASan＋UBSanの各58/58が一致した。別腕と独立別履歴は同じ数値IDでも交差入力を拒否。先行の通常結果・実world付き結果・早期退出の3行と旧#2201固定12件の履歴 `NOT_RUN` を引き継ぐ。 [先行の固定結果](https://github.com/wakairo/NewLang_Compiler/issues/2270#issuecomment-8216527210)
- 読取りログだけを追加した別ビルドと無変更版を24入力×2入口で比較し、終了・診断・生成Cが一致。記録114件、退出の一般走査を省いた224件、実結果を再照合してBODYへ渡した48件、C17でworldを照合した26件を観測した。混在Returnの早期側では代表が7のとき実結果とBODYは3、通常側は7。 [観測表](results/observed.tsv)
- 全CTest、LLVM出力、非公開R入力はFの未実測範囲。自然PRのvalidation・Productionの判定はCの採用条件と併せて扱う。 [復元手順](REPLAY.md)
