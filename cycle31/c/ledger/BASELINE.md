# 第31回 Minus 0.7の完成判定

基線は実main `677dd17f97d34cbd6e2dc51e4d7571594906e103`、tree `0f08e1c4a8bc2ce56892aa6b72dbb6820a3b33f2`。第30回の自然main Fullは必須8/8、実16/16、実checkout11/11を確認済み。仕様はこの版の本文とerrataを用いる。 [基線の検証](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8224311570) · [完成条件](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/docs/NewLang_v0_Completion_Design.md#minus-07を締める条件)

## 着手時に確定した判定条件

- 必須処理の未達、未裁定errata、重大な保証不足を、この回で固定した版と行に対してそれぞれ0とする。通常CHECKと名前付きC17の判定、対象のnative値・責務・退出、違反拒否と出力保全を、行の要件に合わせて確認する。
- 事前固定の24件は、版内正例20・負例4をptr系とHeapArray系に半分ずつ。全件で両入口を照合し、旧22正・旧5負・旧7系統の回帰は別の分母とする。公開例は修復に用いる。 [独立Rの事前固定条件](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8241533014)
- 最終候補と同じHEADの独立F、仮合成treeの必須Fullを採用条件とする。版の完成判定は採用treeとその保証範囲を明記する。完了後に見つかる版内反例は当該版の既知不具合として記録する。main CIだけが残る場合はサイクルを締め、実mainで失敗したときは再開する。

## 採用済みの基線に反映したもの

| 項目 | 基線での状態 | 根拠 |
| --- | --- | --- |
| 第29回の公開9行 | h07、m3、m4、m1、h09、h06、h17、A2、B4を第29・30回で採用済み。各例の値・責務・失敗分岐を固定候補の公開対照で照合 | [#2650](https://github.com/wakairo/NewLang_Compiler/pull/2650) · [#2651](https://github.com/wakairo/NewLang_Compiler/pull/2651) · [第30回公開台帳](https://github.com/wakairo/NewLang_Evidence/blob/fc30485d86866b4a3d04a99201393733881df36d/cycle30/c/ledger/README.md) |
| 追加の退出・Copy直和・未消費actual返却 | 単一所有者終了、a05/a06、a10、i1/i2/i5を採用済み | [第30回の独立F](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8220091751) |
| #2270 | 固定された公開前認証・元状態保全を確認済み。旧#2201の12件は履歴上NOT_RUN | [独立F](https://github.com/wakairo/NewLang_Compiler/issues/2270#issuecomment-8220096010) |
| 旧独立入力 | 第30回は旧正22/22、旧負5/5拒否、目的規範4/5。旧7系統内訳はptr 1、HeapArray 6。この回の最終候補で別々に再計測 | [第30回の隔離回帰](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8220241862) |
| #2628 | 現行の先行ガードつき固定版では重大な不足に数えない。一般の到達不能性と取消条件対照は未確認 | [Mの第29回裁定](https://github.com/wakairo/NewLang_Evidence/blob/3668e5748d06c098c2b37d4f340c00adc39ef260/cycle29_m/VERDICT.md) |

## 公開指摘の追加行

| 確認行 | 原本・代表 | Mの先行裁定・基線の状態 |
| --- | --- | --- |
| 所有者選択の結果をletに束縛し後続で使用 | n1/n2/v9 | 版内。CHECK受理・名前付きC17拒否 |
| 束縛後の利用 | c08、v1 | 版内。両入口P13 |
| 関数内で二つを開き、一方を閉じて残る実元を返す | n3 | 版内。両入口P13 |
| 選択IFの入れ子 | c02、v4 | 版内。両入口CONTROL-PATH-LIMIT |
| 短絡条件の選択 | v5 | 版内。両入口P13 |
| MATCH腕内で同じ元を返却または終了 | d05、v8 | 版内。両入口CUSTODY |
| 単一active loopで当周回に開いた実元を成功時に関数へReturn | e01 | 版内。両入口CUSTODY |
| 同一元を単一active loopで運び、終了 | e03 ptr | 版内。両入口P14。Heap側のloop parameterはDeferred |
| 非Copy Claimを積のフィールドへ格納 | d06、d07 | §16.3.7のフィールド選択範囲外 |
| 競合実元を明示ReturnまたはMATCHで選択 | c03、c07 | §18.1eのDeferred |

公開原本と観測は助言役の固定commit、実施台帳は修復ごとに追記する。 [開発用公開原本](https://github.com/wakairo/NewLang_Evidence/tree/0de5b3211d337cfe7bde315388e2d8793c223b55/advisor-probes/compiler-677dd17f)
