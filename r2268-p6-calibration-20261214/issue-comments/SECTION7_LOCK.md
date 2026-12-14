## R fixed PREP — §7 加算前の範囲 guard

固定 UTC `2026-12-14T13:54:15Z`。同じ独立 R 著者 `/root/r_pank_freeze_reach` の追加校正。固定 spec は `f8327616ad468c0303e7c5cf75aded4cff693e31`。

`step = 10` で `room = 245`。位置 `245` は比較を通って `255` を返し、`246` は加算を実行する前に反対の腕へ進んで元の `246` を返す。述語自体は事前評価した同型 `u8` の全域比較。作者が加えた手順は、上限からの減算、中間束縛1個、guard、超過時の方針、同じ不変値の再使用。§34.7 が明示する型範囲・到達辺の比較事実・Copy の保存を出発点とし、変数を含む `position <= 255 - step` から加算の範囲を証明できるかは未確認。CHECK から native 実値まで今回はすべて未実行。

各 fenced block の内部が原本 bytes。UTF-8、LF、末尾 LF あり。

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `LOCKED_UTC` | 21 | `2e1fb78a74a3ba6770617287abda3c32ed386d52eff783a4316e53b15202d084` |
| `advance-position-oracle.md` | 2997 | `0f90d3caf4afc09f438bbee1cc258763cf73e518ae359d35bc06600f9e3afeda` |
| `advance-position.pank` | 482 | `9df49f219250a3c5df7b359648c9b4713aafe0db963323d106f439417386a07a` |

### LOCKED_UTC

```text
2026-12-14T13:54:15Z
```

### advance-position-oracle.md

```text
# §7 arithmetic calibration oracle

Spec Pank Minus 0.8 at f8327616ad468c0303e7c5cf75aded4cff693e31. The function advances an unsigned byte position when the increment fits. An out-of-range request preserves the old position. This file describes expected behavior from the specification and the source.

| Actual inputs (position, step) | room | Guard | Expected result |
| --- | ---: | --- | ---: |
| (245, 10) | 245 | true. Evaluate 245 + 10. | 255 |
| (246, 10) | 245 | false. Skip the addition and return the old position. | 246 |

## Author proof and CHECK target

1. Bind one intermediate Copy value, room, computed as 255 minus step. Since step is u8, the subtraction is representable for every value 0 through 255. Both guard operands are already-evaluated same-type u8 values. Their comparison is total and has no arithmetic subexpression.
2. The true branch establishes position <= room. For the same immutable step used to form room, this means position <= 255 - step. Therefore 0 <= position + step <= 255. The source evaluates addition only after choosing that branch. The false branch explicitly preserves position.
3. The author supplies one subtraction, one local, one branch with an explicit out-of-range policy, and reuse of the same two immutable actuals. The CHECK question is whether the checker carries the value fact for room and the relation to that same step into the range proof for addition for the full u8 formal domain. The two example calls cannot replace proof of the helper body.

Sections 4.2, 5.2, 6, 18.1, 19.1, 27.4, 34.7 and 34.8 apply. The stated analysis covers integer type ranges, comparison facts on the reached branch, and preservation on immutable Copy values. Whether it derives the variable relation needed here is the calibration question. The mathematical bound establishes the expected valid execution. CHECK acceptance is conditional on demonstrating that bound. A CHECK refusal at the addition records a proof-precision boundary for this source with analytic-minimum membership unresolved. A refusal at subtraction, comparison, literal, ordinary call, or nesting records its own earlier layer and leaves the addition proof unobserved.

## Later observation, currently unexecuted

After CHECK succeeds, keep C17 emission, strict C17 compilation, and native value observation distinct. A future native witness may observe both emitted helper results 255 and 246 or the emitted observe_advance return 0 after its comparisons. Return 1 indicates the exact-fit result differed from 255. Return 2 indicates the exact-fit result agreed and the rejected case differed from 246. The ordinary unit main discards that return, so an exit code of zero alone carries no value evidence. If the emitted callable cannot be observed, mark native value observation unverified.

No CHECK, C17 emission, strict C17 or native measurements were run during PREP. The source uses ordinary safe arithmetic and lexical IF, with no assertion or alternative arithmetic API.
```

### advance-position.pank

```text
fn advance_position(position: u8, step: u8) -> u8 {
    let room = u8(255) - step;
    if (position <= room) {
        position + step
    } else {
        position
    }
}

fn observe_advance() -> u8 {
    let exact = advance_position(u8(245), u8(10));
    let refused = advance_position(u8(246), u8(10));
    if (exact == u8(255)) {
        if (refused == u8(246)) { u8(0) } else { u8(2) }
    } else {
        u8(1)
    }
}

fn main() -> unit {
    observe_advance();
    unit
}
```

[ACTUAL](https://github.com/wakairo/NewLang_Compiler/issues/2268#issuecomment-7701255293) · [C PREP](https://github.com/wakairo/NewLang_Compiler/issues/2268#issuecomment-7701211156)