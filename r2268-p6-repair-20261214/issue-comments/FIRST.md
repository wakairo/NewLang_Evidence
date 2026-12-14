## R FIRST — P6 修復 head の限定独立校正

著者 `/root/r_pank_freeze_reach`、固定 UTC `2026-12-14T14:56:53Z`。規範 `spec-minus-0.8`／`e634cdad8b9e307252f7b80fc28ae222804b8112`、実測指定 head `42be234568e36740d4bb4e485976f1cd233be7cf`。同じ著者による独立校正として、実装・build・実測を参照する前に固定した。

新規正例では、普通 block を通した商／余り `5 / 3 / 0` と Result の `Ok`／`Err` 経路の `4 / 10 / 0 / 71` を想定する。新規負例では、別の値についての guard と、guard が支配しない正常合流の両方で静的拒否を要求する。実出力、observer の報告、判定層、無出力、STOP 条件は oracle に記録した。既存 R01/R03 guard は以前の固定 bytes をそのまま使用する。

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `REPAIR_LOCKED_UTC` | 21 | `69b1be88e73628cef22d9f9fa66144d2fd155f7a317fca1217e3828ea361e0d8` |
| `r01-route-guard.pank` | 730 | `937c9923428952fbd9e24c3e63af6af9ea913bd6b0746b6aa66814264bac1dde` |
| `r03-lane-share-guard.pank` | 732 | `bda412b966c7b93e17ab276a7183132ad458b4a5b2a716ad431b567c89ad22f2` |
| `repair-block-batch.pank` | 868 | `df8503d50234afa6b8a6a8ae52c316a97cd315291c3e7025372221388c2dfee8` |
| `repair-normal-join.pank` | 410 | `dcfa6e204cd659f891bb557dd34658375ad1d35d08d55e5f6c212756bb20e5f2` |
| `repair-oracle.tsv` | 3491 | `fe0148009fd89bd66b7a3e77e0b75efbd16fa948087936c65566da968a34a956` |
| `repair-result-batch.pank` | 1300 | `96a59222049b6430ab7ffe98817cde913c7330fe204a5c93c8c1ea047ae5cf88` |
| `repair-wrong-divisor.pank` | 325 | `69efe864c70507dbff46ffc6351e1d489dc47404f70ecd07659425225d5e14ec` |

下記 block が新規原本の bytes（UTF-8、LF、末尾 LF あり）。既存2本の bytes は [以前の固定記録](https://github.com/wakairo/NewLang_Compiler/issues/2268#issuecomment-7701014600) を使う。 [ACTUAL](https://github.com/wakairo/NewLang_Compiler/issues/2268#issuecomment-7703226736)

### REPAIR_LOCKED_UTC

```text
2026-12-14T14:56:53Z
```

### repair-block-batch.pank

```text
fn settle_batches(total: usize, width: usize, full_batches: bool) -> usize {
    let copied_width = width;
    if (width == usize(0)) {
        usize(0)
    } else {
        let divisor = {
            let local_width = copied_width;
            local_width
        };
        if (full_batches) { total / divisor } else { total % divisor }
    }
}

fn observe_block_batch() -> u8 {
    let full = usize(2) == usize(2);
    let tail = usize(2) == usize(3);
    let blocks = settle_batches(usize(43), usize(8), full);
    let residue = settle_batches(usize(43), usize(8), tail);
    let empty = settle_batches(usize(43), usize(0), tail);
    if (blocks == usize(5)) {
        if (residue == usize(3)) {
            if (empty == usize(0)) { u8(0) } else { u8(3) }
        } else { u8(2) }
    } else { u8(1) }
}

fn main() -> unit {
    observe_block_batch();
    unit
}
```

### repair-normal-join.pank

```text
fn left_after_batches(total: usize, requested_width: usize, inspect: bool) -> usize {
    let captured = requested_width;
    let divisor = if (inspect) {
        if (requested_width == usize(0)) { usize(1) } else { captured }
    } else {
        captured
    };
    total % divisor
}

fn main() -> unit {
    let bypass = usize(2) == usize(3);
    left_after_batches(usize(43), usize(0), bypass);
    unit
}
```

### repair-oracle.tsv

```text
case	polarity	Minus 0.8 sections	targeted obligation and derivation	reach needed to count
repair-block-batch.pank	positive	4.2,5.4,7,18.1-2,19.1,27.4,34.7	The nonzero width on the else edge is the same evaluated usize value delivered by copied_width and the normal lexical block tail to divisor. Neither branch creates a fresh number for the divisor. Quotient 43/8 = 5; remainder 43%8 = 3; zero width takes the earlier return-valued arm and yields 0 with neither operation.	CHECK accept, normal C17 emit, strict GCC C17 O0/O2, native actual 5/3/0 and observer 0. Early rejection records its actual layer as unachieved.
repair-result-batch.pank	positive	4.2,5.4,7,18.1-2,19.1,26.2-4,26.9-12,26.24,27.4,34.7	By-value Result Copy and exhaustive matching use the current actual variant and payload. Ok(11) on total 54 reaches quotient 4 or remainder 10; Ok(0) yields 0 without arithmetic; Err(71) yields its actual payload 71 without entering the Ok arm. Ok guard, lexical Copy tail and argument evaluation preserve the same evaluated divisor under that arm.	CHECK accept, normal C17 emit, strict GCC C17 O0/O2, native actual 4/10/0/71 or executed observer comparisons yielding 0 as witnessed with emitted source lineage. Early sum resolution, MATCH, proof and backend failures are distinct.
repair-wrong-divisor.pank	negative	4.2,5.4,7,18.2,19.1,27.4,34.7	Actuals (47,3,0) reach the division with zero divisor. Guard proves a fact about inspected_width only, while the immutable block result carries requested_width. Same scalar type does not identify the two values.	CHECK must reject at the division proof, statically known zero or its actual call context. After rejecting CHECK, a clean named emit request should also fail with an absent C17 output file and empty stdout. No native run. Earlier unrelated rejection cannot count as target proof.
repair-normal-join.pank	negative	4.2,5.4,7,18.2,19.1,27.3-4,34.7	The inspect=true incoming branch produces a nonzero selected value for every width. The inspect=false normal predecessor carries the original input without a nonzero guard. Actual (43,0,false) reaches a divisor of 0 in the common remainder expression. A single incoming fact cannot justify the merged value.	CHECK must reject at the remainder proof, statically known zero or its actual call context. After rejecting CHECK, a clean named emit request should also fail with an absent C17 output file and empty stdout. No native run. Earlier unrelated rejection cannot count as target proof.

For each positive source, the normal entry returns unit and discards the observer result. Record a native witness of the actual values from the emitted helpers or observer comparisons demonstrably executed on their results; unit-entry exit 0 alone cannot establish the oracle. A witness is separate C17 source using unmodified generated C. All observer predicates compare already evaluated values of the same exact type, without assertions or arithmetic inside comparisons. Its return is 0 when all agree, otherwise the first failing comparison position.

Budget order: new block, new Result MATCH, wrong divisor, normal join, and if time permits unchanged R01 and R03 guard controls. The repair scope is known. This is same-author independent calibration, not a new BLIND trial. An unexpected negative acceptance or wrong-code stops the run. Positive safe rejection and a pre-target unrelated negative rejection record the boundary and leave the target result pending. No observations yet.
```

### repair-result-batch.pank

```text
fn settle_requested(total: usize, request: Result<usize, usize>, full_batches: bool) -> usize {
    let received = request;
    match received {
        Ok(width) => {
            if (width == usize(0)) {
                usize(0)
            } else {
                let divisor = { let copied_width = width; copied_width };
                if (full_batches) { total / divisor } else { total % divisor }
            }
        },
        Err(reason) => { reason },
    }
}

fn observe_result_batch() -> u8 {
    let full = usize(2) == usize(2);
    let tail = usize(2) == usize(3);
    let present = Result<usize, usize>::Ok(usize(11));
    let unusable = Result<usize, usize>::Ok(usize(0));
    let rejected = Result<usize, usize>::Err(usize(71));
    let blocks = settle_requested(usize(54), present, full);
    let residue = settle_requested(usize(54), present, tail);
    let empty = settle_requested(usize(54), unusable, tail);
    let reason = settle_requested(usize(54), rejected, full);
    if (blocks == usize(4)) {
        if (residue == usize(10)) {
            if (empty == usize(0)) {
                if (reason == usize(71)) { u8(0) } else { u8(4) }
            } else { u8(3) }
        } else { u8(2) }
    } else { u8(1) }
}

fn main() -> unit {
    observe_result_batch();
    unit
}
```

### repair-wrong-divisor.pank

```text
fn settle_backup(total: usize, inspected_width: usize, requested_width: usize) -> usize {
    let divisor = { let copied_request = requested_width; copied_request };
    if (inspected_width == usize(0)) { usize(0) } else { total / divisor }
}

fn main() -> unit {
    settle_backup(usize(47), usize(3), usize(0));
    unit
}
```