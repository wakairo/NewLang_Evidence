### ORACLE.md — 補助対照の期待

同じ独立 Track R が元の初回実測・FINAL の後に、凍結仕様から設計した補助対照。元の FIRST の原本と未到達判定を参照先として保全する。通常の `fn main() -> unit` と単一の `u8 -> u8` helper を各 unit に置く。

| 原本 | 前提と期待 |
| --- | --- |
| `01-scalar-div.nl` | 全 `requested` を、0なら7、それ以外ならその値にして `denominator` とする。従って `denominator != 0` は全呼出しで真。同じ評価済み値を `actual` に Copy して `floor(97/actual)` を返す。入力0・5・11で13・19・8。 |
| `02-scalar-add-sub.nl` | 全 `route` で `value` は13か246。 `value ≤ 246` により +9 は22か255。 `raised ≥ 22` を同じ評価済み値の Copy に移して −22。入力0・1で0・233。両契約は全呼出しで真。 |
| `03-scalar-other.nl` | 01 の `actual` の初期化だけを `requested` に替えた静的負対照。入力0では `denominator=7` で契約は真、除数 `actual=0` は別値。CHECK・C17 発行を拒否し、成果物 stdout は0 bytes と予測する。native は対象外。 |

01・02 は既定 check、明示 check、明示 assume のすべてで、CHECK と C17 発行、strict O0/O2 の元 unit と観測 C のビルド、正常実行を予測する。既定と明示 check の観測値は同じ。check の生成 C には helper 由来の契約評価・失敗経路が01で1件、02で2件現れ、assume では省略されると予測する。凍結仕様は真の前提の等価な最適化を許し、assume の検査省略を必須にはしない。生成コードの形と規範上の正しさを区別する。分岐から別途同じ事実を証明する解析も許されるため、この対照だけで assertion が唯一の証明だったとは判断しない。

[§§5.2・5.4](https://github.com/wakairo/NewLang_Compiler/blob/e634cdad8b9e307252f7b80fc28ae222804b8112/docs/reference/NewLang_v0_spec.md#L1052-L1149) · [§§8.1・8.4](https://github.com/wakairo/NewLang_Compiler/blob/e634cdad8b9e307252f7b80fc28ae222804b8112/docs/reference/NewLang_v0_spec.md#L1281-L1344) · [§20.4](https://github.com/wakairo/NewLang_Compiler/blob/e634cdad8b9e307252f7b80fc28ae222804b8112/docs/reference/NewLang_v0_spec.md#L4855-L4863) · [§34.1](https://github.com/wakairo/NewLang_Compiler/blob/e634cdad8b9e307252f7b80fc28ae222804b8112/docs/reference/NewLang_v0_spec.md#L8141-L8147) · [§34.7](https://github.com/wakairo/NewLang_Compiler/blob/e634cdad8b9e307252f7b80fc28ae222804b8112/docs/reference/NewLang_v0_spec.md#L8238-L8252) · [§34.12](https://github.com/wakairo/NewLang_Compiler/blob/e634cdad8b9e307252f7b80fc28ae222804b8112/docs/reference/NewLang_v0_spec.md#L8282-L8288)
