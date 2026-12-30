# 第26回 Track F 条件が既知の所有者返却

**指定の既知条件・名前付きC17の差分は採用可。** 固定候補 `37096d6821f6da7cb59c99427086097473a06133`／tree `b8b89c30bfd227402cf207972662e9dc6ec992fb`、直前親 `700879a5cc5bc7e29bf934cb0bfacddb21752272`／tree `3927524edbc0f3d83b6635cad12521dabb6d8a8e`。未知条件を通す一般化は未成立。中継経由の未知条件ではCHECKとC17の応答が分かれた。

- **仕様とコード。** 固定 `CURRENT_SPEC`、Pank Minus 0.7本文 §§14.5–6、18.1a・d、26.1・12、27.9 とerrataを照合。実rootの現incarnation・元Allocation・実Domain、全体の移転と退出を要する。定義時の権限モデルは同一formal内の相関に限る。定義時の各可能辺の探索を、実行用に選べる条件の事実として扱わない。C17の選択では実bool、実variantと選択腕のtag、返却payloadのptr facts・Allocation/backing・Domainを照合する。 [実条件と定義時の探索](https://github.com/wakairo/NewLang_Compiler/blob/37096d6821f6da7cb59c99427086097473a06133/src/semantic_check.c#L13996) · [返却payloadとC17](https://github.com/wakairo/NewLang_Compiler/blob/37096d6821f6da7cb59c99427086097473a06133/src/c17_copy_call_internal.h#L1908)
- **既知条件。** 原本11は両入口の `P193-CALL-ROOT` から受理へ。独立対照は同じソース定義に実true/falseを渡す。Decline側の同じ領域の値51/83、Take側のタグと元領域の終了、明示Return、条件の定数式と中継を照合。互いに生存中の二つの領域の担当を変更すると `A1:2 A2:2 F1 F2` と `A1:2 A2:2 F2 F1` を切り替えた。割当失敗時には残る成功領域だけを解放。C17の各直接呼出しで渡すboolと返却tag、元payloadからの復元を確認した。
- **負例。** 片方の権限だけを交換した対照は拒否側および受取側とも `P193-CALL-BACKING`／`P193-CALL-DOMAIN`。別ptr/rootでは実端末が `P193-CALL-DOMAIN`、独立定義で別formalのrootを使うと `P193-CALL-ROOT`。終了済みownerの返却、移転済みownerと結果の再利用は `P3-USE-AFTER-CONSUME`。受取側の終了漏れは `P6-AVAILABILITY-JOIN`。
- **未知条件と別の境界。** 原本13および実確保成否を直接渡す `actual-runtime-direct` は CHECK・C17とも `P13-JOIN-PRECISION`。同じ実行時の条件を中継関数へ渡す `actual-runtime-unknown` は CHECK終了0、名前付きC17終了3で同じ精度診断。既存出力と未作成先は保全された。実条件の両辺で固定boolを渡す `actual-runtime-guarded` は両入口受理し、条件の成立・不成立を実行した。各呼出し時点の既知性がC17で必要になる。原本11のinline false派生は非実行腕内の `CUSTODY-TERMINAL-ACTUAL` が残る。公開09／10は `ALLOCATED-ORIGIN-JOIN-PRECISION` を維持。条件付き確保は別範囲。

独立Cloud、GCC 14.2.0、CMake 3.31.10、Release frontend-only。22本で基線は両入口とも22拒否。候補はCHECK 7受理／15拒否、C17 6受理／16拒否。厳格C17 O0/O2と候補ASan＋UBSanは各36/36。全拒否の既存出力・未作成先を保全した。固定両版のHolding恒久試験に成功。Clang・LLVMバックエンド・全CTest・要約だけで返す経路は未実測。
