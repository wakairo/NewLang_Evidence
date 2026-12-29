# 第23回 Track F 事前固定

基線 `ec0fd296e54facaf55a935917cab30123d6b3306`、tree `74ed0e308031ed0bd89fd5878dd88596ce5eb7bf`。基線の CURRENT_SPEC が指す Pank Minus 0.7 と errata を参照した。候補の指定前にソース、期待と実行判定を固定する。 [基線の規範](https://github.com/wakairo/NewLang_Compiler/blob/ec0fd296e54facaf55a935917cab30123d6b3306/docs/reference/CURRENT_SPEC.md) · [errata](https://github.com/wakairo/NewLang_Compiler/blob/ec0fd296e54facaf55a935917cab30123d6b3306/docs/reference/NewLang_Minus_0_7_Errata.md)

## 特殊ループ

§§27.5–8・27.11の実到達carryと出口、§§5.5・17.4の範囲と正しい参照先への更新を判定する。普通のループと、stutter、current、単一break＋局所field変更、腕内、未呼出し定義、初回と後の周の不正な演算を比較する。意味上の受理と実行値を固定し、事前の形認識と実際に通った経路は独立に観測する。正例はCHECK、通常C17生成、GCC厳格C17のO0・O2で実行。負例は両入口で目的箇所の拒否、C出力の保全。診断コード名は実測として記録する。要約の監査と、基線ソースを変えずにcoverageを加えた実行ファイルで、定義判定、形の早期見送り、実体再検査、実際の特殊経路、途中での全取消しの各到達を確認する。coverage実行の一致を通常バイナリと照合する。注意の有無は #2611 に属する。 [#2628](https://github.com/wakairo/NewLang_Compiler/issues/2628)

## 配列の入替え

§3.2c、§§13.5a–b、17.4、25.9・25.11の実place、領域と旧ownerの責務、長さと要素、貸出scopeを判定する。直接と二つの中継、異なるsibling、入替えを伴わない局所書込み、零長、確保失敗と成功、残るspanと要素ref、交換前の長さの再使用、旧ownerのconsumeを含む。個別の期待値と確保・解放列は `oracle.json`。既存の実装上の拒否は規範上の期待とは別に記録する。

統合候補の合格条件は、固定の両入口で誤受理0と失う正しい受理0、実行可能な正例の値と資源列の一致、監査で交換効果の実対象と別置を保存すること。交換は要素書込みとして近似せず、長さ・span・参照先の旧事実を捨てる。未確定前提は監査に残すか、実体を検査する。G07/V07/B19は公開原本を固定して標準4,096で追う。V07のCHECK・C17・公開assertと18／18、G07の14／14、B19の行496の目的拒否と出力保全を要求する。公開集合、編集途中、時間・最大RSSは指定候補のRELEASEに合わせて比較する。候補はCの完全SHA・tree指定を受けてから取得する。 [第23回 ACTUAL START](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8176053184) · [公開原本](https://github.com/wakairo/NewLang_Evidence/tree/8d3cd31cfe51a0fb1077cfa61ec255b54d70461d)

### 事前固定の訂正

初回の `previous-owner-leak` に式区切りのセミコロンが欠けており、目的の検査に届かなかった。初回ソースとoracleは `e71b6423be5e779023f4b7a8e4ef69b055fddcee`、両入口の生診断は `first-observation/` に保存した。訂正版の期待は旧ownerを保持したままの正常退出拒否。span束縛を経由せず、要素refだけを持ち越す追加対照も同時に固定する。どちらもこのコミットへの固定後に流す。
