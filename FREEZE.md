# 第26回 F 独立対照の事前固定

C RELEASE 8207241993 が指定した head と直前の parent を比較する。候補への初回入力前にこのコミットで原本と予測を固定した。期待列は `oracle.json` に記録した。正例で受け取る値は 3 / 97 / 83 / 41。確保 × 2 は別の領域で、正常経路は逆順に終了する。失敗注入 1 は領域なし、2 は最初の領域だけを終了する。

`two-live` 系は独立作成。タグ宣言順と腕順、二つの型の root と owner の配置、unit相当の空腕と Copy 積、明示Returnとtail、元のAllocation／Domain、sum／ownerの再利用、失敗側と非実行腕の責務を個別に照合する。診断指定のない拒否では先頭診断を観測する。`pub-16` は既知呼出しを含むIFの対照として別に扱い、異なる出所を持つ結果の合流の保証には数えない。

`pub-*` は NewLang_Evidence の固定コミット `670e20b610de4e2890e234fa75a28b5d4037e07c` の `advisor-probes/compiler-569d7452/owner-sums` 原本をそのまま保存。09／10／11／13 はRELEASE公表済みの未成立境界。Cの既存 allocator ラッパーは固定候補の `tests/p2507/trace.c` から取得した。
