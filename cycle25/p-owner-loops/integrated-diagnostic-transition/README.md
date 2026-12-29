# 第25回 統合所有者候補の手元全登録と診断期待の追補

全登録を GCC14.2 Debug＋LLVM23.1.3 で実行。最初の統合 `742668898a69d4c5585dc1b0699d39205e58dd68` の既定台帳照合は `tests/p2596/owner-result-cases/delivery.nl` の1行が未登録で入口停止した。通常CLIの実測は終了0・先頭診断なし。CTestは170件成功時点で中断し、その初回console、途中詳細、元台帳REDを `first-corpus-attempt-74266889/` に保持した。

`5b3cf74379ea56629636b482c17b61c1b7c23cbb`（tree `874380eace8fa82a3451fb387b254083f8abe94e`）は上記1行を追加。既定台帳3,041/3,041。全CTestは登録と完了の集合が一致し、1,478件中1,476件が成功。終了8、実時間5,025.04秒。`p1968_guarded_narrowing_span.integration` と `p2524_checked_calls.integration` は、先頭の拒否診断・終了値・stdoutを維持し、助言note 2行で旧stderr期待と差が出た。`p2596_ways.integration` は既定90秒のままで77.23秒、`p2557_owner_continue` と `p2557_holding` も成功した。

最終審査版 `5bca166c4cddc64d53c780bc1cdaad7722109ae0` は上の統合から運用文と2試験だけを変更。Compiler SHA-256 `5a6526516c4bdab285b9271de0ab265b623394dac81584685d1362c295492cab`、source identity `7dccd5931c3cbef54be3419c692dc300f04861df038893a4fafb90311fec66e1`、1,478登録は全登録時と同一。新しい試験を標準CTestで実行し `p1968` 0.65秒、`p2524` 5.36秒、2/2を確認した。予定公開HEAD `8ce1245d4bde66eb0f67b6356e0fd9084cb27ef7` のtreeは審査版と同一 `a59fcd11878d13bbe503890a15dd67ce988b3f01`。先行Wholeと追試の原本を個別に保存した。
