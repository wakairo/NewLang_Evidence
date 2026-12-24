# 統合候補 9a483d43 · 独立 R の結果

対象 `9a483d431f39f4a5675724f19b1f47f875be832e`、tree `00b323a063e6bbb7e70a0659cbdf1a2ed89ff0a3`。基線 `103c058dc362e74732f79d1f86017387973bcdb5`。原本はFIRSTを記録した各独立環境に保管され、Rが測定前後のハッシュを照合した。

| 固定集合 | native | 同値対 | 目的診断 | 誤受理 | 報告 |
| --- | ---: | ---: | ---: | ---: | --- |
| #2416の15例・基線 | 7/10 | 3/5 | 4/5 | 0/5 | [独立基線](https://github.com/wakairo/NewLang_Compiler/issues/2416#issuecomment-8012556695) |
| #2416の15例・統合候補 | 8/10 | 3/5 | 5/5 | 0/5 | [独立再測定](https://github.com/wakairo/NewLang_Compiler/issues/2416#issuecomment-8013801863) |
| #2466の8例・基線・#2470・統合候補 | 0/6 | — | 0/2 | 0/2 | [三版の独立比較](https://github.com/wakairo/NewLang_Compiler/issues/2466#issuecomment-8013854642) |

#2416 は E4a が実値・解放の一致まで到達、N4 が `P6-PAYLOAD-DISCARD` に到達。E1b は CHECK 0 の後に `V1-BACKEND-UNSUPPORTED`、E4b は名前付きの借用payloadで `SUM-BORROWED-MATCH-PROFILE`。M はE4bの停止した操作を選択済みと確認する。Vacantの公開対照には別の値依存の停止がある。 [M の条文判断](https://github.com/wakairo/NewLang_Compiler/issues/2464#issuecomment-8013919417) · [Pの追補RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2468#issuecomment-8013974348)

#2466 は4入力が `PRODUCT-MEMBER-TYPE`、残る4入力が `ALLOCATED-CLOSED-WORLD-PRECISION`。全8件でCHECKの終了値・出力・診断が三版一致した。native に到達した公開例や凍結生成例とは作成条件が異なる。
