# 第26回 P e2 最初の停止と局所修復

- 原本は公開 Evidence の `670e20b610de4e2890e234fa75a28b5d4037e07c:advisor-probes/compiler-569d7452/controls`。無改変の e2 と併記した原本を圧縮資料に収録。
- Compiler 基点 `569d7452c85284e4d437b567eda9417f9938abb8`。初回 e2 は両入口 exit 3、`5:97–5:98 P3-DEAD-DOMAIN`。指定済み出力を保持。
- 局所候補 `514662c1daf5ce309918a26ef9721a30b50a9631`、tree `283e168dc0f28d1de2c2c3af06086ea1327aab18`。GCC 14.2 Debug frontend-only、`-O0 -g0`。非実行の腕で型付き payload の消費を照合し、Domain ID を持つ場合は従来の終了条件を適用。ID を新設する経路はない。
- 原本 e2、e3、e_relay3 と実 Spare の対照は通常 CHECK と C17。GCC 14.2 と Clang 23.1.3 の O0/O2 で各通常と ASan/UBSan、計32 native 終了。Domain のみなので各回の確保・解放列は空。既存 p2468 harness も GCC で成功。
- 型、網羅、未終了、重複、実 live root、実 loan はともに目的の拒否で指定済み出力を保持。旧 §18.1c 比較は product の非実行腕で旧 P5 のまま。関数中の条件付き owner 返却と追加 variant の調査は別記する。
- 恒久試験は `python3 tests/p2468/run.py <newlangc> gcc-14 none`。調査段階の一候補。公開採否と全件は未判定。
