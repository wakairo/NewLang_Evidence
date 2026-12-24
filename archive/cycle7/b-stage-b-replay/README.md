# 段階Bの固定頭での再測定（Track B）

旧審査が指定した Compiler `f96893d29f792e4d2ddd8089e0e8b0a0f0b9ca0a`（tree `5924dbdc5360b08c0c769fb1e5d26de1b721ca2b`）を別 checkout で GCC 14.2.0 Debug、frontend-only として構成した。現存する基線と同じ生成器・4,000行の台帳・3,837入力を照合し、同じランナーで再測定した。 [旧審査](https://github.com/wakairo/NewLang_Compiler/pull/2460#issuecomment-7990143749) · [固定した台帳とランナー](../b-join-baseline/README.md)

- 正例2,638件のうち670件が strict C17・GCC O0・native に到達した。値の assert があるものは408件、残り262件は正常終了を観測した。
- 拒否期待1,199件はすべて CHECK exit 3。目的診断137件の内訳は Domain 不一致72件と寿命終了65件。手前の精度診断は1,062件。原本のない163行は測定対象外。 [集計](summary.json) · [分類別のCHECK](check_diagnostics_by_classification.tsv)
- 行別 TSV は main `103c058dc362e74732f79d1f86017387973bcdb5` と4,000行全20列が同一で、SHA-256 `7eefb51806cbd31cee83002a6ed83275eb79554ad24e44b3bf0e40e0a0598b25`。 [共通の結果](../b-join-baseline/results.tsv)

旧審査の拒否期待1,159件・目的診断134件との差は、現存集合に対する段階Bの固定頭と現 main の違いで説明できなかった。旧集計の40行差と目的診断3件差の帰属には、当時の行別台帳または集計条件が必要。

再構成した固定頭では、期待を単一ラベルに限った目的診断がちょうど134件（Domain 69、stale 65）。`domain+stale` の3件は最初の Domain 診断を目的診断として数えた。`domain` だけを期待し `P3-UNKNOWN-PROVENANCE` で止まる40件のうち、統合候補では12件が `ALLOCATED-DOMAIN-MISMATCH` に進む。この40件が旧集計との差に当たるかは、元の行別台帳が未確認のため判断できない。 [行別の補足](cohort-accounting.json)

復元時は固定commitから `cmake -S <source> -B <build> -DCMAKE_C_COMPILER=/usr/bin/gcc-14 -DCMAKE_BUILD_TYPE=Debug -DNEWLANG_FRONTEND_ONLY=ON`、次に `cmake --build <build> --target newlangc --parallel 2`。実測バイナリのSHA-256は `dbe543e11a018ead912c53582a03ac7c5241f80813e4362c5068419d799252c3`。 [構成ログ](configure.log) · [ビルドログ](build.log)
