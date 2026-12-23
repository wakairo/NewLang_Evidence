# PR #2444（候補 3a7df794）の審査の記録

比較の相手は main `151ddf83`。compilerはGCC 13.3.0のDebug、frontendのみ。

| 記録 | 内容 | 結果 |
| --- | --- | --- |
| `baseline-loops.txt` | 開始時の基線（`../cycle4-baseline-151ddf8/loops`）を候補で再測定 | 安全な15例すべてnative。危険な4例は算術の検査で拒否 |
| `lp4.py`, `big4.txt` | loopで変数、field、struct、sum、配列2つを更新し、structとsumを持ち回る乱数program 3,600件。独立の評価器で、xの全256値とkの0〜3を確かめる | 危険な1,800件はすべて拒否。安全な1,800件のうち1,328件がnativeで値一致（GCC 13.3 O1 + ASan/UBSan、GCC 14.2 O2）。残り472件は算術の範囲で拒否 |
| `lpz.txt`, `vf.txt` | 前のサイクルの乱数検査を2,000件と1,500件 | 誤受理0、値の誤り0。C17の停止18件と `x < 0` の警告6件は以前からの形 |
| `loops-hand/` | 事実の失効を狙った手書き25例と、対になる安全な7例 | d10、d20、d23は読み直すと適法。残る22例はすべて拒否。安全な7例はnative |
| `definition-vs-call.txt` | 危険な定義32形 | 受理0 |
| `oom.py` | 5つのsourceで、メモリ確保の失敗を約3,700点に注入 | crashと途中までの出力は0 |
| `array-return/` | 独立Rで残った2組の停止原因の切り分け | 途中のReturnの後だけで配列を書くと停止。loopがなくても起きる |
| `perf/` | loopを持つhelperを重ねたとき、場所を増やしたとき | helperを7段重ねて1.9秒。持ち回る事実が多い形は3段で2.8秒、4段で作業量の上限 |
