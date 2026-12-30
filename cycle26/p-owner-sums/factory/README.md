# 第26回 失敗し得る関数から一つの実 owner を返す

Compiler `cbb8e8b079eebb548131360d2cd2d3d093bbd01b`、tree `a939cc7b25f6de8f31a3fa491b1b1666b03edf02`、親 `37096d6821f6da7cb59c99427086097473a06133`。GCC 14.2 Debug frontend-only、`-O0 -g0`。固定CLI SHA-256 `871d7c48952eb13417004fa3e793e737422b01a9abab75f48f13bab1bccacf03`。

## 原本と対照

- 09は無改変で通常 CHECK と指定先 C17 を通過。GCC 14.2 と Clang 23.1.3、各 O0/O2、各通常と ASan/UBSan の成功とOOMで16/16 native。元の確保は1バイト、成功 `A1:1 F1`、失敗 `N1:1`。
- 09とその5対照は計104 native。戻り値を明示的に返す wrapper、直接の呼出し引数、別の評価とletによる移転、追加 Copy variant が宣言にある形、外側の実 owner を保つ形を含む。外側の値61を内側終了の前後に検査。全成功 `A1:1 A2:1 F2 F1`、外側の失敗 `N1:1`、内側の失敗 `A1:1 N2:1 F1`。
- 先に受け取った値を一度終了してから次を確保する単位は24 native。その両呼出し間で同じ終端を実 Vacant に使う。原本11を含む既知条件の5形を同じCLIで88 native再確認。計216 native。
- 二重移転、未処理の責務、別の実originを選ぶ例、同じタグ名の異なる名義型、異なる外側効果、終了後の返却、片腕の責務残り、本文なしのC宣言の8負対照は両入口で拒否、指定済みCを保持。追跡3,041件、GCC/Clang sanitizerのholding、GCC p2468、変更Cの整形を確認。
- 10の同時に未確定な二つのownerはまだ両入口 `ALLOCATED-ORIGIN-JOIN-PRECISION`。13の未確定条件は `P13-JOIN-PRECISION`。09の最初のC17停止と、それとは独立の全経路再検査試作は各初回資料に残す。

## 入口と実ownerの照合

1. 普通の `try_allocate_one` の真正な成功腕が返した一つの完全な owner product から、Allocation の値と backing、pointer の出所と現在の incarnation、実 Domain を取り出す。元の grant の Allocation に一致し、全てがこの試行の入口より新しいことを検査。失敗腕は空の variant を返し、両方から試行自身の値と資源を除いた照合世界は、入口の実 bindings、世代、領域、bytes、貸出し、責務と一致することを検査する。
2. 戻る直和の tag は未確定。成功時の実 payload を一つと、到達する owned/empty の tag を保持する。無条件に存在する payload occurrence が無い。全体を移す普通の let と call で同じ値を渡す。次の別の確保を重ねて未確定な実ownerを二つ保持するケースは範囲外。
3. 実 call に入った独立に検査済みの終端で、両方の実 tag について消費を検査。空の arm の検査用cloneでのみ実grantが存在しない状態へ投影する。所有腕は元の payload と実領域をそのまま使う。全体の経路探索で選んだ代表や一方の後状態を、両方のC17証拠として用いない。
4. C17では既存の名義tag付きunionと既存のmalloc分岐、実tagのswitchを使う。sealed origin の実Some/Noneと実tag、戻りpayloadのAllocation/region、ptr facts、Domainを照合。消費側では元の二つのtagと各armの元の根/領域/Domain終了を検証。生きていた外側の資源は戻り直和のpayloadに含まれない。

実体ありでは上記を実行可能。`--audit-summaries` で09の定義は通常検査を通る。`open_letter`の要約は `returns another owner or link`、`close_letter`は `takes another owner or link`、両方とも実 call の `answered:false`。本文の無い場合は、条件付きの発行元と実tag、元root/Allocation/Domainの相対位置、タグごとの貸出しとcaller effects、終了/解放/返却を検証できる明示契約が必要。現行の本文無し宣言での新しいowner発行は扱わない。

公開助言版原本は Evidence `670e20b610de4e2890e234fa75a28b5d4037e07c:advisor-probes/compiler-569d7452`。`verify-factory.py <展開先> <newlangc> gcc-14 <clang-23>` と `verify-refusal.py` は固定 Compiler checkout から動く。定常のLLVM全件と自然CI、独立Fの裁定はTrack Cの記録を参照。
