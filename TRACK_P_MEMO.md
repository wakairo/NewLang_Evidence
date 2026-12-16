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

#2294 では、積型を含む短絡右辺、固定フィールド書き込み貸出内、関数登録をしない公開 fragment CHECK で、有効な値域の根拠が範囲照会より前に遮られた。P の対照は退役経路と既存入口を先に対応づけ、同じ値の証明が文脈をまたいで使えるかを試す。初版前の FIRST と全件回帰を活用する。[指摘と提案](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7764229625) · [C の完了記録](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7761097208)

### 固定の対照試験と実装の判断

- FIRST では変更・退役する判定の呼出元をたどり、影響する既存入口と専用 consumer、その契約、基点の到達層を記録する。関係する組を再実行可能な試験にする。今回なら登録済み関数／公開 fragment、貸出内外、assertion／短絡の成立辺／正常合流・早期 Return 後を候補にする。普通の呼出しと専用 consumer には、変換あり／なしと実引数の来歴を組み合わせる。
- 同じ型・評価済みの値・到達辺を保つ正例と、別由来・失効・到達する範囲外の負例を同じ候補で測る。一致を期待するのは各入口が共有する契約。たとえば CLI と公開 fragment は CHECK の受理と結果を照合し、対応する入口では C17/native の実値と評価回数も測る。拒否では最初の失敗層と、その入口が保証する出力・状態の保全を確認する。
- 値域判定は、型、同じ値の来歴、使う地点で有効な事実と到達辺に基づく。登録済み本体の有無などで照会前に判定が変わる箇所は、その条件が意味論または選択済みの契約で必要か確認する。名前解決、貸出や所有、専用 consumer の適格性はそれぞれの操作の契約で判断する。[採用版の変換判定](https://github.com/wakairo/NewLang_Compiler/blob/c6ff814902310d1c22f786c1105f7122059e8738/src/semantic_check.c#L2722-L2798)

### 事前読みと振り返り

- 既存入口への影響が広い置換では、初回公開前の固定私有候補を対象に、F の CODE-FIRST を C に打診する。見る箇所は変更した判定と、その根拠が届く入口。修復で判定や再検査を変えた箇所も次の公開前に照合する。R の FIRST は候補閲覧前に独立して固定する。
- 所見ごとに最初の失敗層と短い根拠を残す。「意味論上必要な条件の漏れ」「既存契約の解釈」「独立な機能間の干渉」「試験・観測」のどれが関わったかを記録する。#2294 の正常合流と早期 Return 再検査は値の事実の再計算も論点だった。次回は初版前の検出、独立審査で初めて出た所見、固定公開版・修復巡数、production 差分を確認する。干渉が反復する箇所は設計改善の候補にする。採否は現行仕様と凍結済みの能力・安全性で判断する。[合流の実測](https://github.com/wakairo/NewLang_Compiler/issues/2290#issuecomment-7757754212) · [再検査の実測](https://github.com/wakairo/NewLang_Compiler/issues/2290#issuecomment-7758607967) · [C の着手時裁定](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7755896898)
- 行5を扱う場合は、初期値と到達可能なすべての `Continue` で同じ header の事実を保てることを先に検証する。既存の責務をその契約で代替できる範囲を実測し、`ordinary_scalar` の退役範囲を判断する。[行5の B 評価](https://github.com/wakairo/NewLang_Compiler/issues/2291#issuecomment-7755975137)
- HANDOFF／STOP を区切りに、P が所有する使い終えた worktree・clone・ビルド生成物を棚卸しする。原証拠は Evidence で復元照合してから不要なローカルコピーを整理し、空き容量と inode を確認する。[ディスク運用方針](https://github.com/wakairo/NewLang_Compiler/blob/c6ff814902310d1c22f786c1105f7122059e8738/docs/NewLang_Evidence_Archive_and_Codex_Cloud_Disk_Policy.md)
