## P FIRST · #2316 — 編集前の基点実測と固定条件

保護 main `045f73826a62e121498523fb2580f7cc6b42ff98`／tree `59d8cb405d273613c1f50e0956d9043948f84839` の clean checkout で GCC 14.2 の frontend-only Release をビルドしました。`newlangc` SHA-256 は `1331f294cbadb8122d4ef29d1dad24d0d65d77c06ba5c183a505cba8ebaa6ddb`。Pank Minus 0.8 の tag は `e634cdad8b9e307252f7b80fc28ae222804b8112` に peel し、基点の仕様 blob は `489b8ca8b421137c810cb86e22d5a0b9c15f660c` です。以下の14入力と oracle は P が用意し、tracked file の編集前に測定・固定しました。[ACTUAL](https://github.com/wakairo/NewLang_Compiler/issues/2316#issuecomment-7826363271)

| P 原本 | bytes／SHA-256 | 基点の最初の観測 | 固定 oracle |
| --- | --- | --- | --- |
| `direct-u8.nl` | 466／`f906ffb02f0fb960dea8b833ac0d3b86470b91a1b88557e657f1ae0aa7b0b0d6` | CHECK／owned／C17／strict GCC O0/O2 native 0 | 19 系とは独立の u8 の対照。実初期値38、実旧値47、現在91、別 local 61 |
| `direct-usize.nl` | 467／`26509e57a23d79f41d942ec5d314311fb382f743553a17c5b34cb2df872eac08` | CHECK／owned／C17／strict GCC O0/O2 native 0 | 直書き。初期19、store 後の実旧値41、現在57、別 local 73 |
| `escaping-ref.nl` | 230／`831a0701a2aad3736e1d01f2c1bd0786bf796f0f5746094a626d02b5db5ec18e` | CHECK 3／owned対照 未到達／発行 3 `P8-EXIT-DEPENDENCY` | 終了した貸出しの外へ ref を運ぶ地点で `P8-EXIT-DEPENDENCY` |
| `named-read-usize.nl` | 356／`fbdc146fc733d1866220a424cb3510b26e085e910b0c7d3840613b7b3137e5d3` | CHECK 3／owned対照 未到達／発行 3 `LOCAL-READ-PROFILE` | read formal の Copy 経由で19、元の19と別 local 73 |
| `named-u8.nl` | 728／`458ec1e5e90c5ce9ee3e17b283920cde869f9c2229e5e0ed14412134e49a9e0e` | CHECK 3／owned対照 未到達／発行 3 `LOCAL-READ-PROFILE` | 同じ実 ref を二 formal で受ける。helper 内の順序、実旧値47、現在91、別 local 61。direct-u8と同じ oracle |
| `named-write-usize.nl` | 660／`3b333cebfafa02518a844f1d109faabc1b40af312c29f1dd05dc116ec36bc0dd` | CHECK 0／owned対照 0／発行 4 `V1-BACKEND-UNSUPPORTED` | unit の set 後、二つの exchange を記述順に一回ずつ実行。実旧値31→47、caller 現在59、別 local 73 |
| `other-zero.nl` | 348／`6e4d8c9e211c463f916399621bf24e35330cdb771febdf2045e3e34ff94a31c9` | CHECK 3／owned対照 未到達／発行 3 `USIZE-DIVISION-ZERO` | 実旧値に関する事実を別 place の除数に使うと `USIZE-DIVISION-ZERO` |
| `pointer-helper-u8.nl` | 513／`c4837cfb0999707ffe045e5cffc30ce431dc967439d4b919a292f9bcb26ea032` | CHECK 3／owned対照 未到達／発行 3 `LOCAL-READ-PROFILE` | 同じ実 ptr の再貸出しから read helper へ渡し、pointer-inline-u8 と同じ観測 |
| `pointer-inline-u8.nl` | 414／`21e7121083fc1f223f26fffef866d0c77d6acb0c0713dca379ae2da8eed9c4af` | CHECK 0／owned対照 1／発行 4 `V1-BACKEND-UNSUPPORTED` | 生存する local の実 ptr の Copy を再貸出し。更新前の38と、同 incarnation の再貸出しを通じた現在91、別 local 61 |
| `shadowed-helper.nl` | 239／`10d65a89a2114b65b3406bec31014609b0525bbf577b7c25a3a2a611cba515e2` | CHECK 3／owned対照 未到達／発行 3 `P3-NOT-CALLABLE` | 同名 local を実 callee として使う位置で `P3-NOT-CALLABLE` |
| `stale-pointer.nl` | 280／`d46c731e784c83174afc64fb58c04924ba021ad311c47dbe723b77ab60ff2f78` | CHECK 3／owned対照 未到達／発行 3 `P3-STALE-POINTER` | local の生存終了後に再貸出しする地点で `P3-STALE-POINTER` |
| `updated-zero.nl` | 288／`c10c61a872496f4da87a2b3e55fcabdcfa8fcd491563b6ad6dbe481bba7d4a1b` | CHECK 3／owned対照 未到達／発行 3 `USIZE-DIVISION-ZERO` | helper が実際に0を store した後の除数は `USIZE-DIVISION-ZERO` |
| `wrong-mode.nl` | 205／`ac4d9d64b96b5ee55bf629984a2a05a3dfb637c5641d251f12a8313caf3f3e58` | CHECK 3／owned対照 未到達／発行 3 `P3-TYPE-MISMATCH` | read ref を write formal へ渡す実引数で `P3-TYPE-MISMATCH` |
| `wrong-type.nl` | 203／`a2725cce54206d1872e06de74a97753460d61d6d73577c782975ce7171b5bc81` | CHECK 3／owned対照 未到達／発行 3 `P3-TYPE-MISMATCH` | u8 の write ref を usize formal へ渡す実引数で `P3-TYPE-MISMATCH` |

基点の正例は strict native **2/7**。named write の owned 対照は、実旧値31→47と各更新47→59を source-issued body から観測しました。pointer の直接 read は CHECK を通りますが、通常の owned entry 選択を要求する対照が nonpass で、発行も4です。負例7件はすべて CHECK／発行3、stdoutゼロ、既存ファイル保全。初回 raw と入力の一覧（SHA-256 `af7d872c8c7d2ab32f3337ca8fc2a3368e9e81eaf1541b27229f9cbbe34166f7`）を保全しました。

**実作用の根拠。** 独立定義では既存の symbolic formal が持つ相対的な referent で型・access・依存を検査し、実呼出しでは既存の argument 評価と body replay が、caller の実 ref と exact formal を同じ世界に結びます。C17 側はその actual/formal 対応を検証し、同じ元 place・incarnation・scope のアドレスを渡します。read は current Copy、store は unit を返す一回の更新、replace は実旧値と一回の更新。C の引数評価順序には依存せず、既存の実引数ステージと source-issued post-state を用います。pointer 対照は既存の `ptr_from_ref`、Copy、`loan_read_ptr` の実物と借り直しを確認します。

**重点検査。** P の正負14件、真正 owned と strict GCC／Clang の実行、更新後の値と独立した local、既存 #2314 の9件および直接・固定 field・pointer・swap の関連回帰を選びます。変更した CHECK／発行経路に効く sanitizer、OOM・rollback と named-output/no-clobber を実行し、未実行範囲と理由を HANDOFF に記録します。網羅マトリクスは Required CI です。新たな規範・権限・安全性・証拠の問題は C RELEASE の STOP に従います。
