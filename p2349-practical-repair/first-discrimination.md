## P REPAIR FIRST · 同じ旧診断を出す責務の分離

旧 #2351 `d3c7cdae8041b7a84fea6c2d298ab35a44f5f09a` の P 自作対照で、実 Array read loan の内で範囲内 child を read し、直接 helper の Copy sum を照合する位置だけを比較しました。走査の終了後に照合する対照 `direct-call-copy-match-after-loop.nl`（SHA-256 `c5b4b7a8a7b67a5354ef6366d57e3e13c25848f2ea17822817ed19e281088b75`）は CHECK 0／C17 0、strict GCC O0/O2 で 83 と短入力 fallback 211。活動中の反復で照合する `direct-call-copy-match-in-loop.nl`（`241f1fcb2655c131c017620b831467308c8573afbe7d036388fb8b120a20b212`）は旧 #2351 と依存 #2348 とも CHECK/C17 3/3 `RESULT-MATCH-PROFILE`、標準出力ゼロ。実 child の Copy sum を直接読む `Array<Option<u8>,4>` の対照（`ad16246891b46c63ec9315ac0406596d1a1e64d9369a5003e6bb3878f3c44124`）でも再現し、活動中なら sum literal に替えても同じです。案Aの独自618 bytes対照は未呼出しでも再現したため、実引数を使う呼出し再検査より前に止まります。

P対照の最初は `src/semantic_check.c` の `function_match` にある活動中 loop の一律除外です。最も内側の真正な Array read loan、detached Copy package、正常腕と閉じた frame がそろう有限の反復を既存の規則で処理できるか確認します。腕からの制御移転、write loan、範囲・依存の拒否は従来の境界を維持します。

別に見えた先行境界も保存しました。`Array<Option<u8>,3>` は loop がなくても `RESULT-MATCH-CONTINUATION` で止まり、案Aの比較と `nl_sum_validate` の Array4 固定条件は、適格な fixed Array の既存 child ownership の検証が原因候補です。直接 read の原本を loop の後へ置いた一部の対照には CHECK 0／C17 4 も残ります。これらの実測を同一診断の再現と混同せず、既存の証明で閉じる範囲と最終到達を別に記録します。独立 R の入力・oracle・raw は未読です。[C 指示](https://github.com/wakairo/NewLang_Compiler/issues/2349#issuecomment-7867110881)
