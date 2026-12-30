# 片腕だけ Return する直接 MATCH

**Pank Minus 0.7 の実装下限内の正例。** `issue(mark)` は同じ単位の既知・非循環な直接呼出し。§§26.9、26.12、26.26、34.4 に従って一度評価し、選ばれた実 `Full(Ticket)` の payload を全体移転する。Full 腕は同じ実 root、Domain、backing を順に終了して exact `u8` を関数へ返す。確保失敗の Empty 腕に新しい責務は無く、`u8(0)` を `let result` と関数の末尾式に渡す唯一の正常辺となる。 [Fの固定ソース](https://github.com/wakairo/NewLang_Evidence/blob/8be3c70adc6406c25615f7977afacd16d4f88bfe/groups/match/inputs/inline-return-one.nl) · [§§26.9、26.12](https://github.com/wakairo/NewLang_Compiler/blob/c7881021ab61c7154c15f9a3f8b850da4ad28a8e/docs/reference/NewLang_v0_spec.md#L6848-L6992)

§§26.24–25、27.3、27.9 は Return を MATCH の正常結果・状態・後続の評価から除外する。各退出では実責務を確認する。§§34.1、34.4、34.8/E8 の有限の直接呼出し、実 payload、退出ごとの効果で証明できる。異なる live root の単一結果への合流、借用の持出し、数値の一般推論は要らない。`CUSTODY-MATCH-CONTINUATION` は選択済み実装残件で、errata は不要。既存18組の集計を維持し、旧09直接MATCHの退出別観測として保持する。 [§§26.24–26](https://github.com/wakairo/NewLang_Compiler/blob/c7881021ab61c7154c15f9a3f8b850da4ad28a8e/docs/reference/NewLang_v0_spec.md#L7222-L7242) · [§27.9](https://github.com/wakairo/NewLang_Compiler/blob/c7881021ab61c7154c15f9a3f8b850da4ad28a8e/docs/reference/NewLang_v0_spec.md#L8048-L8069) · [§34.1](https://github.com/wakairo/NewLang_Compiler/blob/c7881021ab61c7154c15f9a3f8b850da4ad28a8e/docs/reference/NewLang_v0_spec.md#L8834-L8839) · [§34.4](https://github.com/wakairo/NewLang_Compiler/blob/c7881021ab61c7154c15f9a3f8b850da4ad28a8e/docs/reference/NewLang_v0_spec.md#L8880-L8885) · [§34.8/E8](https://github.com/wakairo/NewLang_Compiler/blob/c7881021ab61c7154c15f9a3f8b850da4ad28a8e/docs/reference/NewLang_v0_spec.md#L8956-L8962)

| 固定版 | 当該 F 入力の通常 CHECK / 名前付き C17 | 最初の診断 |
| --- | --- | --- |
| `c7881021` | 3 / 3 | `P9-MATCH-PRECISION` |
| `814708be` の F 独立検証 | 3 / 3 | `CUSTODY-MATCH-CONTINUATION` |
| `557e8443` の M 再実行 | 3 / 3 | `CUSTODY-MATCH-CONTINUATION` |

M の両版で、拒否時に既存 named C17 の内容・inode・mtime が保持された。この入力の native 実行は未達。 [F報告](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8210699313) · [M再実行](inline-return-one.json)

`557e8443`（tree `cc0c3b4e005eeb038b06fd8568468a34dadd1831`、GCC 14.2 Release frontend、SHA-256 `481923162b95158691364a4c31028347f7f149553efac2193b3dc1742043392c`）では、元の独立対照7本と旧原本6本が通常両入口で終了0。独立7本と旧09の束縛版は GCC 14.2 の厳格 C17 O0/O2で、確保成功・失敗の52経路が確保／解放列と期待値に一致した。以前の CHECK／C17 差の公開原本も両入口0だが、元の誤った期待値があるため実行した正例には数えず、訂正版で8通りの失敗マスクを観測した。 [固定候補](https://github.com/wakairo/NewLang_Compiler/commit/557e84431a1cc651b0e451183433fa53c7e5d4ed) · [両入口](../observations/557e8443/checks.json) · [GCC実行52件](../observations/557e8443/native.json)

再実行はこの一つ上のフォルダーの scratch コピーで `python3 observe.py /path/to/newlangc observations/replay` と `python3 observe_native.py observations/replay gcc-14`。F の片腕 Return は `--check supplement/inline-return-one.nl` と、既存の名前付き出力先を用いた `--emit-c17-to` で照合できる。
