# Track P メモ

## 次の実装1サイクルで確かめること

#2289 採用後に P が担当する次の production 変更1件で、選択済みの一般則を初版でどこまで扱えたかを振り返る。判断の基準は現行仕様と凍結済みの合格条件。

- **実装前の FIRST** に、規則が必要とする条件と、その条件を保ったまま変えられる形を短く書く。値の同一性・有効性・到達辺など、今回の変更に効く軸を選ぶ。
- **初回公開前** に、無関係な条件を変えても通る正例と、必要な条件を外すと拒否される負例を同じ候補で試す。実装や再検査が個数・形・既知値で分岐する箇所は、どの必要条件に対応しているかを確認する。#2289 であれば、無関係な carry の追加／別の除数と、同じ helper の早期 Return／正常に到達する範囲内・範囲外が対照になる。
- **初回 HANDOFF** に、実測した対照と未達・未検証を残す。完了時（採用または STOP）に下の欄を埋め、対策を続けるか、次に直す点を一行で決める。

### 振り返り記録

| 項目 | #2290／#2294（2026-12-16 完了） |
| --- | --- |
| 対象・初回公開 HEAD | ordinary 整数値保持変換の共通化。初版 `8aa810cb`、採用版 `1ef69eb`、採用 main `c6ff8149`。選択済みの直接算術と不変 let／Copy が同じ型・値の来歴・到達辺を検査する経路へ移り、旧専用判定を退役した。行7は「済」、production 差分は +576／−494。最終ローカル1,537/1,537、R の凍結原本6/6、PR 必須8/8。[P Issue](https://github.com/wakairo/NewLang_Compiler/issues/2290) · [初回 HANDOFF](https://github.com/wakairo/NewLang_Compiler/issues/2290#issuecomment-7757396993) · [C 完了記録](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7761097208) |
| 独立審査が初めて試した合法な変形と初版の結果 | R は、範囲外の辺が Return して残りの正常辺が合流する原本05で、不変 Copy の変換が CHECK で拒否されることを実測した。C17/native は未到達。範囲外の辺が実際に到達する06は予測どおり拒否。F は、独立した普通の呼出しの C17 拒否と、無関係な積型を含む assertion 付き `usize→u8` の CHECK 拒否を静的に発見し、P が基点との比較で再現した。[R 初版 FINAL](https://github.com/wakairo/NewLang_Compiler/issues/2292#issuecomment-7757592816) · [F 初版 FINAL](https://github.com/wakairo/NewLang_Compiler/issues/2293#issuecomment-7757596842) · [P の比較実測](https://github.com/wakairo/NewLang_Compiler/issues/2290#issuecomment-7757754212) |
| 公開版数・実装差し戻し | 審査に渡した固定 HEAD は **5版、公開後の実装修正は4巡**。`8aa810cb → 195ff9f3 → cb87f1d → 2f8d7b4 → 1ef69eb`。前回 #2289 の3版・2回より増えた。初回公開から採用まで3時間16分21秒。最後の必須 CI 成功は最終 HANDOFF から29分13秒後。私有試作での STOP と最終修復時の Clang の試験コード警告も原記録に残した。[C 完了記録](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7761097208) · [最終 HANDOFF](https://github.com/wakairo/NewLang_Compiler/issues/2290#issuecomment-7760494836) |
| 初回公開前の検出・次に変えること | FIRST で必要条件に沿う26対照を固定した。直接式／let・Copy、別値・失効、短絡、早期 Return と正常辺、同一反復を測った。選択回帰は私有試作で21/27。P1933 の選択値と別由来の実引数の境界が緩み、旧拒否が C17 発行に変わったため公開を止めた。公開前に P2143 と p11_limits の全件試験の失敗も拾った。次回は、この対照を退役経路が支えていた各入口と既存 consumer の資格へ対応づける。[FIRST](https://github.com/wakairo/NewLang_Compiler/issues/2290#issuecomment-7755941747) · [私有 STOP](https://github.com/wakairo/NewLang_Compiler/issues/2290#issuecomment-7756392277) · [初回 HANDOFF](https://github.com/wakairo/NewLang_Compiler/issues/2290#issuecomment-7757396993) |

比較の起点は #2289 の公開3版・実装差し戻し2回。公開前の frontend/C17 全件試験で既存回帰16件を拾い、公開後の独立審査で carry 個数・算術結果の範囲・外側 Copy と、修復版の早期 Return の不足が判明した。 [#2136 の裁定](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7728527802) · [#2289 初版の審査](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7735056869) · [#2289 の完了記録](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7737942836)

### 公開後の4巡から分かったこと

| 確認時の HEAD | 初回前に対照にできた点 |
| --- | --- |
| `8aa810cb` | 旧 widening consumer が要求する実引数の来歴を、資格のない普通の呼出しにも課していた。C の「変換の有無」の指示も広く読めたため、適用範囲を訂正した。積型が共存する assertion の入口と、R の正常合流後の Copy の不足も同時に修復した。[C の訂正](https://github.com/wakairo/NewLang_Compiler/issues/2290#issuecomment-7757500479) · [C の初版判定](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7757521855) |
| `195ff9f3` | 積型が共存すると assertion で得た上限は使えても、同じ値を絞る短絡右辺が範囲照会前に拒否された。実呼出しの早期 Return 再検査では、実引数と無関係な不変リテラルの事実も失った。後者は初版で通った形の後退だった。[C の判定](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7758412348) · [3 pin の比較](https://github.com/wakairo/NewLang_Compiler/issues/2290#issuecomment-7758607967) |
| `cb87f1d` | 普通の固定フィールド書き込み貸出に入るだけで、貸出先と独立な Copy の assertion が範囲照会前に遮られた。貸出と Change の資格を保ち、値の証明を別に照会した。[C の判定](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7759241516) |
| `2f8d7b4` | 貸出を回復した修復にも登録済み関数を前提とする判定が残り、関数登録を行わない公開 source-fragment CHECK が後退した。基点／候補を同じ公開 API で測り、同じ字句 Copy の値域証明を復元した。[C の判定](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7760049689) · [最終実測](https://github.com/wakairo/NewLang_Compiler/issues/2290#issuecomment-7760494836) |

## 次の1サイクルで試すこと

必要条件を保つ変形と破る対照を FIRST に置く方法は続ける。今回の直接式／Copy の比較と公開前の回帰検出は有効だった。今回追加するのは、**退役する判定が支える既存入口と、その入口で結果を受け取る consumer の棚卸し**。#2294 では算術や値の組合せを試しても、入口で別の資格に弾かれる組合せが残った。

- FIRST と初回公開前に、退役・変更する判定の呼出元をたどる。関係する各入口について、基点での到達層と結果を一行にし、同じ根拠を保つ正例と、別由来・失効・到達する範囲外など必要な条件を外す負例を選ぶ。CLI の先の C17 と、公開ライブラリの CHECK は各契約で観測する。
- 根拠が同じでも周辺条件が変わる箇所を優先する。今回なら普通の呼出し／専用 consumer に変換あり・なしを交差させる。assertion／短絡／合流、貸出内外、登録済み本体／独立 fragment は、変更した入口が実際に通る組を選ぶ。正例は実値・評価回数、負例は最初の拒否層・失敗時の出力や状態の保全まで確認する。
- 次回の振り返りでも、初版前に検出できた不足、独立審査で初めて出た不足、固定公開版と実装修正の巡数を記録し、入口を先に照合した効果を判定する。
