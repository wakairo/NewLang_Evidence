## R FIRST — 既定 check と明示 assume の ordinary assert

独立 Track R が #2303 本文と凍結 Pank Minus 0.8 から固定した FIRST です。非ゼロ除算と通常加減算の正例は同じ原本を両モードで比較します。別値の負例、既定 check の trap 専用原本をそれぞれ含めます。著者・閲覧範囲・固定時刻は ACTUAL に記録しました。 [ACTUAL](https://github.com/wakairo/NewLang_Compiler/issues/2303#issuecomment-7796271879)

### 固定入力

#### 01-div-order-copy.nl

```newlang
fn choose_divisor(older: usize, newer: usize) -> usize {
    if (older == usize(95)) {
        newer
    } else {
        usize(1)
    }
}

fn observe(value: usize, expected: usize) -> unit {
    if (value == expected) {
        unit
    } else {
        loop () {
            continue();
        }
    }
}

fn main() -> unit {
    let cell = usize(95);
    let sampled = loan_write(cell) { |w|
        choose_divisor(replace(w, usize(12)), replace(w, usize(0)))
    };
    assert(sampled != usize(0));
    let divisor = sampled;
    let quotient = usize(95) / divisor;
    observe(quotient, usize(7));
    observe(cell, usize(0));
    unit
}
```

#### 02-add-sub-bounds.nl

```newlang
fn adjust(route: usize) -> u8 {
    let count = if (route == usize(0)) {
        u8(8)
    } else {
        u8(244)
    };
    assert(count <= u8(244));
    let raised = count + u8(11);
    assert(raised >= u8(19));
    let fixed = raised;
    fixed - u8(19)
}

fn observe(value: u8, expected: u8) -> unit {
    if (value == expected) {
        unit
    } else {
        loop () {
            continue();
        }
    }
}

fn main() -> unit {
    let low = adjust(usize(0));
    observe(low, u8(0));
    let high = adjust(usize(1));
    observe(high, u8(236));
    unit
}
```

#### 03-div-other-value.nl

```newlang
fn choose_divisor(older: usize, newer: usize) -> usize {
    if (older == usize(95)) {
        newer
    } else {
        usize(1)
    }
}

fn observe(value: usize, expected: usize) -> unit {
    if (value == expected) {
        unit
    } else {
        loop () {
            continue();
        }
    }
}

fn main() -> unit {
    let cell = usize(95);
    let sampled = loan_write(cell) { |w|
        choose_divisor(replace(w, usize(12)), replace(w, usize(0)))
    };
    assert(sampled != usize(0));
    let divisor = cell;
    let quotient = usize(95) / divisor;
    observe(quotient, usize(7));
    observe(cell, usize(0));
    unit
}
```

#### 04-false-check-trap.nl

```newlang
fn select_value(route: usize) -> usize {
    if (route == usize(0)) {
        usize(0)
    } else {
        usize(18)
    }
}

fn main() -> unit {
    let evaluated = select_value(usize(0));
    assert(evaluated != usize(0));
    unit
}
```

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

### PREDICTIONS.md — 実測前の予測

| 原本 | 既定 check | 明示 assume |
| --- | --- | --- |
| `01-div-order-copy.nl` | 通常 CHECK と C17 発行を受理。生成 C の1件の assertion について条件評価と失敗経路を予測。strict C17 O0/O2 と native は正常、商7・最終値0を `observe` で確認する。 | 受理。C17 から契約の runtime 条件評価・trap 経路を省くと予測。通常の2回の置換、除算、観測分岐は同じ意味を保ち、両 native 実行で同じ値。 |
| `02-add-sub-bounds.nl` | 通常 CHECK と C17 発行を受理。生成 C の2件の assertion について条件評価と失敗経路を予測。strict C17 O0/O2 と native は正常、結果 `0,236` を `observe` で確認する。 | 受理。C17 から契約の runtime 条件評価・trap 経路を省くと予測。加減算と観測分岐は同じ意味を保ち、両 native 実行で同じ値。 |
| `03-div-other-value.nl` | 非ゼロ前提を証明できず静的拒否。C17 発行要求の成果物 stdout は0 bytes。strict C17・native は未到達。 | 同じ静的拒否。 `sampled` の真の fact で `cell` の除算を受理しない。発行・実行の後続は同じ。 |
| `04-false-check-trap.nl` | 通常 CHECK と C17 発行を受理すると予測する。C17 に条件から到達する診断付き trap、又は等価な無条件 trap。strict C17 ビルド後、時間上限付き native 観測で診断付き異常終了を確認する。 | 実測対象外。偽の契約を assume で実行しない。 |

01・02 の各正常 native は終了値0、stdout・stderr 各0 bytes を予測する。C17 の assertion 由来の評価・失敗経路と、観測用の普通の分岐・ループは区別する。実装が等価に check を最適化する場合や assume に検査を残す場合は実測上の形の差を記録し、規範違反の判定と区別する。04 の終了状態は診断と合わせて記録し、特定の exit code や文言を規範条件に含めない。通常 CHECK や発行の先行層で止まった場合は、対象判定と未実行の後続を区別する。

モードの対照は、契約モードの指定を省略した通常 CLI と、通常 CLI で `contracts=assume` を明示した実行。CLI のオプション綴りは固定 HEAD の RELEASE で公開インターフェースを照合する。候補の取得・ビルド・実測はその別 RELEASE 後。

### 公開証拠

#### FILE-LIST.txt

```text
643	1aa5e95c4868d5bf6b182961386014dd97ac24d407767918dfa3d6c2c167c136	01-div-order-copy.nl
573	bc5bd788e739bf34b0008aa39f0bc895e19b7947606b4c55945c4adeadce6d58	02-add-sub-bounds.nl
640	7e2e6c8144f094df92c9b34f06da4b2fe4d0b853986762c44a3d4d08b6158896	03-div-other-value.nl
237	3ad4ebe403ecf3a5ab4ef1f7f605f3e665ac4519e4e43e9fac9a61581c913961	04-false-check-trap.nl
4584	b9ec6d4c5cb2ef260c94d56dae2024ef0d8bb434b56c0b72941487ac026ff1fd	ORACLE.md
2477	0e064d1677e1b280ce31d9bc97712975f3fbb268c78759b57c65bfd0f8b09bc1	PREDICTIONS.md
```

一覧の列は bytes、SHA-256、ファイル名の順で、区切りはタブです。原本は UTF-8、改行は LF、末尾に LF が1つあります。
