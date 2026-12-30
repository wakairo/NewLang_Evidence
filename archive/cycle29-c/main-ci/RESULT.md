# 第29回 #2650 採用後の main CI

2026-12-30 JSTに、実main push e165edcdaee105632f821ff88d74baec78dddc5b、tree 4cba2dcd30eab2e2a7f44d022b791cfe0b58ed9c を確認した。[Compiler validation 52725544617](https://github.com/wakairo/NewLang_Compiler/actions/runs/52725544617) と [Production 52725544687](https://github.com/wakairo/NewLang_Compiler/actions/runs/52725544687) はともに最新attempt 1で成功。mainの必須チェック8件は同じheadとGitHub Actions integrationに対応し、実ジョブ16件もすべて成功した。

| 実行 | CTestの合格件数 |
| --- | --- |
| GCC／GCC Release／Clang | 各1,480 |
| ASan a1／a2／a3／a4 | 369／370／369／369 |
| UBSan u1／u2 | 各737 |
| Production f1／f2 | 739／740 |

11の実行枠の原ログで、git checkoutのコミット、環境観測のtree、Full、接頭辞の指定なし、CTestの個々の結果と最終集計を確認した。5つの集約ジョブは各シャードの成功と同一の分割計画を確認した。追加した所有権ケースを含む p2557_holding.integration は GCC、Clang、ASan、UBSan、Production で通過した。ProductionのFullはLLVMを使わないCHECK・C17/native参照の範囲。

GitHub APIの採用後コミット、最新run、attempt別jobs、必須ルール、check run、および2本のattempt別原ログから検証記録を作成した。ジョブごとの実ログ抜粋、採用後コミットとチェックの対応、原ログZIPのSHA-256は [verification.json](verification.json) に収録した。
