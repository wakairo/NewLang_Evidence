# 第25回 Track F 所有権統合の静的照合（実行前・保留）

[RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8189427055) · [範囲](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8189419364)

GitHub Git commit API で 5bca166c4cddc64d53c780bc1cdaad7722109ae0 の tree a59fcd11878d13bbe503890a15dd67ce988b3f01 を確認。compare の merge base は実基点 34a0c9efbb37f42fcb3c612f00dcac343d179876（22 commits、40 files）、所有権比較元 ace7637467a38f48fc140425307bb3d35ca711cb（19 commits、30 files）にそれぞれ一致。後者の差分と固定版の試験入力・ドライバを読んだ。Cloud 未接続のため以下は静的観察と期待値のみ。仕様全文の照合、ビルド、CHECK、C17、native は未完了。

- §18.1a–c。src/semantic_check.c の custody_terminal_actual は既知の variant の whole sum を要求し、対象 payload の3欄を nl_owner_package_relations に渡す。終了照合用に root、incarnation、domain、backing と実権限を保存。src/c17_copy_call_internal.h は custody の本体を instance で区別し呼出し名にも反映する。実出力で Empty と Held の両方の呼出し先を要確認。
- §27.5–9。src/control.c の nl_control_affine_sum_slot は既知 variant の非Copy・非heapの package に loose と外側所有者なしを要求。tests/p2557/holding.py は無変更運搬を正例、取り落としを P5-SCOPE-OBLIGATION、実 owner 交換を P14-LOOP-PRECISION とする。owner_continue.py の複数 owner、書込み終了、古い境界や貸出しの失効、各退出経路の実判定は未確認。
- §13.5c・§26.26a。src/function_summary_internal.h は引数にも結果と同じ summarized_value_type を適用。適用可能という判定だけでは元領域・長さの伝達は証明できない。tests/p2596/owner_result.py の要約監査と通常実体の両方が必要。

## 独立対照の再現条件（未実行）

固定版の tests/p2557/holding/exact-native.nl で最後の2つの let の順だけを逆転し、custody を displaced より先に終了する。鍵は元のまま 17 と 23。tests/p2557/holding.py の native と同じ strict C17、trace.c、malloc/calloc/free wrap、P2507_FAIL=0,1,2 で、通常は A1:40 A2:40 F2 F1、初回失敗は N1:40、次回失敗は A1:40 N2:40 F1 を期待。対の負例は displaced の終了を u8(17) に替え、未処理旧値の拒否を確認する。

tests/p2596/owner-result-cases/delivery.nl の relay(decide(array, ready)) を relay(relay(decide(array, ready))) に替える。Accepted と Retry の両経路で元の結果と解放回数を保存すること。通常 A1:3x1 F1 A2:3x1 F2、初回失敗 N1:3x1 A2:3x1 F2、次回失敗 A1:3x1 F1 N2:3x1。負例は Retry の release_heap(array) だけを削除する。

各入力を --check と --emit-c17-to で照合し、拒否時は既存の出力ファイルの保存も検証する。上記は合格記録ではない。
