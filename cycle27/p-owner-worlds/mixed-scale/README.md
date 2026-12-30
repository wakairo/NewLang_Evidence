# 混在MATCH候補の1–3所有者比較

候補 Compiler `3e45dffa958d2db893b1f6a4554e1435d24bbeea`、tree `1f50753562bac78b773376bbb3839d562b670976`、基線 Compiler `c7881021ab61c7154c15f9a3f8b850da4ad28a8e`。GCC 14.2 Release frontend。両CLIと、557e測定から再利用した12入力のSHA-256を固定した。

ptrとHeapArray、同時と逐次、1・2・3個をそれぞれ同じソースで確認した。基線と候補を毎回交互に並べ、順を反転しながら各7回、計168回のCHECKを実行した。実時間、user/system CPU、最大RSSの個票は `observations.tar.gz`。中央値は `mixed-scale.tsv`。共有ホストで実測した。

| 所有者・配置 | 候補時間中央値、1 / 2 / 3個 (ms) | 候補RSS中央値、1 / 2 / 3個 (KiB) |
|---|---|---|
| ptr・同時 | 4.005 / 7.567 / 8.172 | 3616 / 4308 / 5268 |
| ptr・逐次 | 4.037 / 7.072 / 9.442 | 3616 / 4372 / 5148 |
| HeapArray・同時 | 3.296 / 4.569 / 5.544 | 3156 / 3732 / 4052 |
| HeapArray・逐次 | 2.714 / 5.088 / 7.387 | 3188 / 3668 / 4052 |

候補は12条件の全測定でCHECK 0。基線のptr同時2/3は従来の `ALLOCATED-ORIGIN-JOIN-PRECISION`、基線の残り10条件はCHECK 0。固定入力は配置数の比較用。この補足の測定は、混在MATCH自体のnative検証とは別に行った。
