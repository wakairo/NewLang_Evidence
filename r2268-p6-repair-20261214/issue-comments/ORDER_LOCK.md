## R fixed supplement — unsigned の大小比較と非ゼロ

固定 UTC `2026-12-14T15:01:42Z`。実行済みの新規4本と旧 R01 を保持し、未実行の旧 R03 の代わりに、同じ指定 head／同じ build の第6入力を別に固定する。旧 FIRST は再使用し、追補はこの記録に分ける。同じ著者による追加校正で、この入力の測定前に source と oracle を固定した。

型付き `usize(0) < width` の true edge で、Copy した同じ width に非ゼロ事実が届くかを調べる。事前期待は商 `7`、余り `1`、zero arm `0`、observer `0`。比較、除数の証明、C17、実値の各到達を区別する。 [C PREP](https://github.com/wakairo/NewLang_Compiler/issues/2268#issuecomment-7703329396) · [既存 FIRST](https://github.com/wakairo/NewLang_Compiler/issues/2268#issuecomment-7703238815)

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `ORDER_LOCKED_UTC` | 21 | `9daf8bed5423293585f5d7c29004e8fa2e1814213dcb6a52b9681fd7468e0cf4` |
| `repair-order-width.pank` | 751 | `0c2bdd37b5e0aa8aa102cb4acb1e5afade6be47bda5d7d8a8c7f59d9455a9264` |
| `repair-order-width-oracle.md` | 1668 | `681706193d7155c77b0f6edaa017216b2e312eafe41f47373b8b4e306fb96349` |

以下は UTF-8、LF、末尾 LF ありの原本。

### ORDER_LOCKED_UTC

```text
2026-12-14T15:01:42Z
```

### repair-order-width.pank

```text
fn load_parcels(items: usize, width: usize, count_full: bool) -> usize {
    let divisor = width;
    if (usize(0) < width) {
        if (count_full) { items / divisor } else { items % divisor }
    } else {
        usize(0)
    }
}

fn observe_order_width() -> u8 {
    let full = usize(4) == usize(4);
    let tail = usize(4) == usize(5);
    let complete = load_parcels(usize(50), usize(7), full);
    let residue = load_parcels(usize(50), usize(7), tail);
    let empty = load_parcels(usize(50), usize(0), full);
    if (complete == usize(7)) {
        if (residue == usize(1)) {
            if (empty == usize(0)) { u8(0) } else { u8(3) }
        } else { u8(2) }
    } else { u8(1) }
}

fn main() -> unit {
    observe_order_width();
    unit
}
```

### repair-order-width-oracle.md

```text
# Unsigned ordered nonzero fact

Frozen Minus 0.8 §§4.2, 5.2, 5.4, 7, 18, 27.4 and 34.7. Both operands of usize(0) < width have exact type usize, so evaluating the predicate is a total comparison; it performs no arithmetic. On the true edge 0 < width entails width != 0. The immutable Copy binding divisor is the same evaluated width. Both quotient and remainder therefore satisfy the unsigned divisor precondition wherever their respective nested arm is evaluated. The width-zero execution takes the outer alternative and evaluates neither operation.

| (items, width, count_full) | reached edge | Expected actual value |
| --- | --- | ---: |
| (50, 7, true) | positive width; quotient | 7 |
| (50, 7, false) | positive width; remainder | 1 |
| (50, 0, true) | zero-width fallback | 0 |

Expected CHECK accept, normal named C17 emission, strict GCC C17 and native actual 7/1/0 at O0/O2; observer return 0, or first mismatch code 1/2/3. Unit main drops that observer result. Inspect emitted branch placement and use a separate same-TU C witness for actual helper/observer values where available. An earlier comparison rejection leaves nonzero-fact extraction unobserved. A division/remainder-proof rejection after comparison reaches the targeted CHECK proof but does not establish C17 support or native values. Unsafe admission or wrong-code is STOP C.

This separately fixed sixth input replaces the budgeted but unrun old R03 guard replay. It does not alter any prior FIRST or results. This is a same-author supplemental calibration after the four new inputs and old R01 were observed under the same build. The results of this input were still unobserved at lock.
```