### ORACLE.md — 凍結仕様から導いた oracle

`assert(P)` の `P` は、副作用のない実 bool。ここでは直接の lexical Copy 値と型付き literal の比較だけを使う。値の取得と状態更新は assertion の外に置く。通常演算の前提は演算が実際に読む値に必要で、同じ評価済み値の不変 Copy には fact を渡せる。普通の関数に暗黙の証明義務を負わせないため、01 は `main` 自身が値を作り、02 の `adjust` はすべての `route` に対して assertion を成立させる。

| 原本 | 規範上の判定と観測値 |
| --- | --- |
| `01-div-order-copy.nl` | 両モードで受理・正常終了。初期 `cell=95`。左の `replace` は旧値95を返し12を書き、右は旧値12を返し0を書く。実引数 `(95,12)` で `sampled=12`、貸出終了後の `cell=0`。真の assertion は `sampled ≠ 0`。同値の不変 Copy `divisor` で `floor(95/12)=7`。観測値は商7、最終値0。 |
| `02-add-sub-bounds.nl` | 両モードで受理・正常終了。 `route=0` は `count=8`、その他は244。`count ≤ 244` は同じ値を読む加算に適用され、`raised` は19または255。`raised ≥ 19` は不変 Copy `fixed` の減算に適用される。 `route=0,1` の結果は `0,236`。 |
| `03-div-other-value.nl` | 両モードで静的拒否。01から `divisor` の初期化だけを `sampled` から `cell` に変更。契約は `sampled=12` で真。後の `cell` は別の評価済み値0なので除算の非ゼロ前提が成立しない。C17 成果物と native は未到達。 |
| `04-false-check-trap.nl` | 既定 check の trap 観測専用。 `select_value(usize(0))` の実結果0を束縛し、`evaluated != usize(0)` が偽になる。確認するのは §8.4 の診断付き trap と正常終了に至らないこと。後続の危険な算術は置かない。 |

01 の実引数を逆順に評価すると `(0,95)`、`sampled=1`、商95、最終値12になるため、両観測値で区別できる。01・02 の `observe` は通常の分岐で一致時だけ正常完了し、不一致時は `loop ()` の明示 Continue に入る。したがって契約検査を省略できる assume でも、正常終了を観測値の一致に使える。将来の native 観測では両モードとも時間上限を置き、不一致分岐などによる未終了は正常とは扱わない。

既定 check では assertion の条件と偽の場合の診断付き trap を意味として保つ。真と証明できる場合の等価な最適化や、既知の偽を等価な無条件 trap にする表現を許す。明示 assume では真の前提として使え、runtime check は省略可能。真のケースに対し検査コードを残すこと自体は §8.4 違反にならない。副作用のある `replace` を含む通常の評価順と、出力値の意味は両モードで同じ。

[§§5.2・5.4](https://github.com/wakairo/NewLang_Compiler/blob/e634cdad8b9e307252f7b80fc28ae222804b8112/docs/reference/NewLang_v0_spec.md#L1052-L1149) · [§7.1](https://github.com/wakairo/NewLang_Compiler/blob/e634cdad8b9e307252f7b80fc28ae222804b8112/docs/reference/NewLang_v0_spec.md#L1225-L1246) · [§§8.1・8.4](https://github.com/wakairo/NewLang_Compiler/blob/e634cdad8b9e307252f7b80fc28ae222804b8112/docs/reference/NewLang_v0_spec.md#L1281-L1344) · [§13.8](https://github.com/wakairo/NewLang_Compiler/blob/e634cdad8b9e307252f7b80fc28ae222804b8112/docs/reference/NewLang_v0_spec.md#L3126-L3179) · [§17.4](https://github.com/wakairo/NewLang_Compiler/blob/e634cdad8b9e307252f7b80fc28ae222804b8112/docs/reference/NewLang_v0_spec.md#L3820-L3835) · [§18.2](https://github.com/wakairo/NewLang_Compiler/blob/e634cdad8b9e307252f7b80fc28ae222804b8112/docs/reference/NewLang_v0_spec.md#L4402-L4418) · [§20.4](https://github.com/wakairo/NewLang_Compiler/blob/e634cdad8b9e307252f7b80fc28ae222804b8112/docs/reference/NewLang_v0_spec.md#L4855-L4863) · [§27.8](https://github.com/wakairo/NewLang_Compiler/blob/e634cdad8b9e307252f7b80fc28ae222804b8112/docs/reference/NewLang_v0_spec.md#L7585-L7636) · [§34.1](https://github.com/wakairo/NewLang_Compiler/blob/e634cdad8b9e307252f7b80fc28ae222804b8112/docs/reference/NewLang_v0_spec.md#L8141-L8147) · [§34.7](https://github.com/wakairo/NewLang_Compiler/blob/e634cdad8b9e307252f7b80fc28ae222804b8112/docs/reference/NewLang_v0_spec.md#L8238-L8252) · [§34.12](https://github.com/wakairo/NewLang_Compiler/blob/e634cdad8b9e307252f7b80fc28ae222804b8112/docs/reference/NewLang_v0_spec.md#L8282-L8288)
