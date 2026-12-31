# 第31回 #2654の短絡選択から呼出し側へ続く対照

**`owner-effectful-incompatible-c17.nl` はMinus 0.7の通常入口の下限内。C17生成は未達。** 保護main `677dd17f97d34cbd6e2dc51e4d7571594906e103` の正本blob `272bd6917caa484ad6313731e410f0375fecb49f` で裁定した。 #2654のF公開例に続くP対照で、原本は候補 `68d19ba389817ef27ef3cbe9494b7284d68acc86` の `tests/p2557/holding.py` が生成する。 [#2654](https://github.com/wakairo/NewLang_Compiler/issues/2654) · [Fの公開対照](https://github.com/wakairo/NewLang_Evidence/blob/f27f58167eafe85805a4d685bd2348f88dbed885/inputs/own-v5-probe-true.nl) · [再現した原本](owner-effectful-incompatible-c17.nl)

## 規範

- `main` の `match second` は、実 `Cabinet` を消費して `Sealed` の実payloadだけを束縛する。 `Cabinet::Sealed(claim)` は同じ実 `Claim` を `choose` 呼出し前に包む。 `choose` の選択腕の入り口には、この既存wholeと第一の既存wholeがAvailable。 `match` の両腕はunitで終わり、外側の `first` は両方で消費済み、 `second` はscrutineeで消費済み。 [§§26.1–3](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/docs/reference/NewLang_v0_spec.md#L6546-L6724) · [§26.12](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/docs/reference/NewLang_v0_spec.md#L6981-L6992) · [§§26.24–26](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/docs/reference/NewLang_v0_spec.md#L7222-L7242)
- `pick_first && probe()` は真の左辺で右項を一度だけ実行する。この呼出しは `main` の `Sealed` 腕にだけ届く。右項は独立した `Option<HeapArray<u8>>` の確保を試み、成功時には今得た `scratch` を一度解放する。既存の `Cabinet` への操作は `choose` の実際に選ばれた腕だけが行い、一方を元のままtailへ移し、他方を `close_letter` で終了する。 [§7.4](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/docs/reference/NewLang_v0_spec.md#L1433-L1459) · [§18.1e](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/docs/reference/NewLang_v0_spec.md#L4594-L4606) · [§26.26a](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/docs/reference/NewLang_v0_spec.md#L7244-L7274) · [§27.4](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/docs/reference/NewLang_v0_spec.md#L7528)
- `chosen` は選択した実wholeを受け、次の `close_letter` がその実variantを照合する。 `Vacant` は値0、 `Sealed` は元のDomainの読み取りを終えて同じrootとDomainを終了し、元のAllocationを解放して実値5または6を返す。選択後に使うptrは常に結果packageの実payloadから得る。到達辺と呼出しは有限、非循環で、同じ意味的単位に本体がある。 [§§34.2–3](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/docs/reference/NewLang_v0_spec.md#L8858-L8875) · [§34.8/E8](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/docs/reference/NewLang_v0_spec.md#L8956-L8962)

§18.1eで保留される異なる元の明示Return、汎用MATCH結果による選択、選択腕内で作り直した結果は使わない。二つの認証済み経路で生成計画が同一であることは現行実装の出力条件。有限の通常直接呼出しとその後続に対する仕様の下限は保つ。版の台帳では #2654のF公開対照の改善と、後続呼出しを含むこのC17未達を記録する。 [完成判定の設計](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/docs/NewLang_v0_Completion_Design.md#minus-07を締める条件)

## 固定候補での独立観測

同候補のtreeは `562d6f92d0a54819ef27b2b94d911d501d616019`、実行したDebug frontendのSHA-256は `b7afd1c3c76f0112acd726a35829bf521ffd231aef1c9e612ebebdbe75856c11`。原本はCHECK 0、名前付きC17 4、既存出力のセンチネルを保全。原本のnativeは未実行。 [先頭診断](owner-effectful-incompatible-c17.c17.stderr)

[各腕で終了する対照](finish-in-each-arm.nl) は、同じ分岐で同じ順序に実領域を終了するが、選択結果のwholeを関数結果として後続に渡さない。CHECK 0、名前付きC17 0。GCC 14.2.0の厳格C17 `-O2 -Wall -Wextra -Werror -pedantic` と既存 `tests/p2507/trace.c` の割込みで、以下の4起動が終了0、stderr空、期待順と一致。原本でも規範上は同じ確保・解放と読み取りが期待される。

| 注入 | 確保・解放の順 | 最後に閉じる値 |
| --- | --- | --- |
| なし | `A1:1 A2:1 A3:2x1 F3 F2 F1` | 5 |
| 第一のLetter | `N1:1 A2:1 A3:2x1 F3 F2` | 0 |
| 第二のLetter | `A1:1 N2:1 F1` | 5。probeは未実行 |
| probeのHeapArray | `A1:1 A2:1 N3:2x1 F1 F2` | 6 |

表の値は条文と初期化値からの期待。nativeログは確保・解放順を集計する。両方のLetterが失敗する場合もprobeを実行せず値0。第一のLetterとprobeが失敗し第二が成功する場合は第二だけを終了し値6。複数同時失敗の2ケースはこの計測の分母に入れない。

## #2655追補　二つの別の空タグ

[固定P入力](https://github.com/wakairo/NewLang_Evidence/blob/36ea0d2c7c59ec3455da17e9185bc31198e7ab20/cycle31/p-2655/inputs/distinct-empty-tags.nl) も **Minus 0.7の通常入口の下限内**。中間候補 `2828c70e61a0b930c3cf9180978dbd3b8b7587ee` で両入口が `P13-JOIN-PRECISION`、名前付き出力は保全というPの固定観測を、版の未達に分類する。Mはこの候補を再実行していない。 [Pの固定観測](https://github.com/wakairo/NewLang_Evidence/blob/36ea0d2c7c59ec3455da17e9185bc31198e7ab20/cycle31/p-2655/observed/entry-boundaries.tsv)

`Cabinet { Vacant, Denied, Sealed(Claim) }` は§26.1の有限な名義直和。 `open_letter` と `open_denied` は各実成功の別個のClaimを `Sealed` へ包み、失敗時にはそれぞれ `Vacant` と `Denied` を返す。 `f` は既存wholeを両方受け、選択のtailで一方をそのまま移し、他方を網羅的な `close_letter` で終了する。有限の通常呼出しで、現在タグと実元は各到達辺に対応する。 [§26.1](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/docs/reference/NewLang_v0_spec.md#L6546-L6569) · [§18.1e](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/docs/reference/NewLang_v0_spec.md#L4594-L4606) · [§34.2](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/docs/reference/NewLang_v0_spec.md#L8858-L8864) · [§34.4](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/docs/reference/NewLang_v0_spec.md#L8880-L8885) · [§34.8/E8](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/docs/reference/NewLang_v0_spec.md#L8956-L8962)

空タグは両方とも領域解放を持たず、variantの識別では別々に扱う。 `probe` が成功なら第一を選び、第一の確保が失敗していれば `Vacant` の値0。 `probe` が失敗なら第二を選び、第二の確保も失敗していれば `Denied` の値1。成功したLetterを選んだ場合は実値がそれぞれ5、6。 `main` の `assert(n <= u8(6))` はこの四値を区別しない。修復の判定で空タグ1も確かめるには、第二のLetterとprobeの同時失敗で値と出力を照合する。実Allocationの責務は `Sealed` の各実元だけに対応する。
