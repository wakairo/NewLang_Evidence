## R fixed PREP — Minus 0.8 校正 source と事前 oracle

固定 UTC `2026-12-14T13:45:18Z`、著者 `/root/r_pank_freeze_reach`。旧 #2259 の R01 と R03 に対する別入力。各対の対象 helper と期待値は旧 FIRST と同じ。R01 は `37 / 61 / 19`、R03 は `4 / 0 / 0`。call result はすべて比較前に普通の Copy local に受ける。対の比較式が3個ずつ同じ順で一致することをテキストで照合した。

guard の観測関数は成功時 `0`、最初に食い違った比較の位置を `1 / 2 / 3` で返す。assert の観測は check mode と実行された比較を確認する。通常の unit `main` の終了だけでは値を判定できない。C17 は将来の層であり、この PREP で CHECK、C17、strict C17、native は全件未実行。先に拒否した場所と標的の義務を分ける条件、述語の評価自体の安全性、§7 の overflow 証明の手数は下記 oracle に記録した。

[ACTUAL](https://github.com/wakairo/NewLang_Compiler/issues/2268#issuecomment-7700999948) · [旧 FIRST](https://github.com/wakairo/NewLang_Compiler/issues/2259#issuecomment-7696159014)

各 fenced block が原本 bytes。UTF-8、LF、末尾 LF あり。表の数はブロック内部の byte 数。

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `LOCKED_UTC` | 21 | `9b16e8a695a5adf0fc0d5c69f60f7900abd6f7683519ba468d60efa88c3c71ce` |
| `oracle.tsv` | 4460 | `1ac9c8552b849613f676cb6a04c10cd9c7cac4acf51bb24b14b15e473069f600` |
| `r01-route-assert.pank` | 577 | `4087628f0f0fd110436d764bdf51be7d1c531535f5ae52b0fdbf7f50b1dc155b` |
| `r01-route-guard.pank` | 730 | `937c9923428952fbd9e24c3e63af6af9ea913bd6b0746b6aa66814264bac1dde` |
| `r03-lane-share-assert.pank` | 579 | `3ce1bfc9f45afb920b716f16326b3bd17c330e6001f094a837e31d51dc8dfcf8` |
| `r03-lane-share-guard.pank` | 732 | `bda412b966c7b93e17ab276a7183132ad458b4a5b2a716ad431b567c89ad22f2` |

### LOCKED_UTC

```text
2026-12-14T13:45:18Z
```

### oracle.tsv

```text
case	polarity	frozen sections	wanted CHECK layer and early-reject attribution	predicted value and native witness	predicate safety and proof burden
r01-route-assert.pank	positive	4.2,5.2,6,8.4,18.1,19.1,27.4,28.1,34.7-8	CHECK should reach ordinary typed calls, same-type Copy locals and §8.4 check-mode predicate eligibility; record an earlier expression or call rejection at its own location, before attributing an assert failure.	route(true,37)=37; route(true,19)=61; route(false,19)=19. Observe those values or retained check-mode comparisons on their actual results, then observer result 0; a diagnostic trap signals assertion failure and is not expected.	Each predicate is one same-type u8 equality over an already evaluated immutable Copy local and an in-range literal; no arithmetic, conversion, call or side effect inside a predicate.
r01-route-guard.pank	positive	4.2,5.2,6,18.1,19.1,27.4,28.1,34.7-8	CHECK should reach typed calls, Copy-local comparisons and nested IF normal result joins; record any earlier failure by phase.	Same raw results 37,61,19 and observer value 0. First failed comparison returns 1,2,3 in comparison order. The guard is independent of §8.4.	Same typed, total comparisons over Copy locals; no additional arithmetic proof.
r03-lane-share-assert.pank	positive	4.2,5.2,5.4,6,8.4,18.1,19.1,27.4,28.1,34.7-8	CHECK should reach unsigned division and transfer the nonzero fact from lanes to its immutable Copy divisor in the nested arm; the observation assertion is a separate subsequent layer.	lane_share(29,6)=4; lane_share(29,0)=0; lane_share(0,6)=0. Observe those values or retained check-mode comparisons on their actual results, then observer result 0; a diagnostic trap signals assertion failure and is not expected.	Each predicate is one same-type usize equality over a Copy local. No division inside any predicate. The existing outer zero guard alone proves nonzero for divisor on its reachable division arm.
r03-lane-share-guard.pank	positive	4.2,5.2,5.4,6,18.1,19.1,27.4,28.1,34.7-8	CHECK should reach the same nonzero proof, then typed Copy-local comparisons and nested IF joins; record any earlier failure by phase.	Same raw results 4,0,0 and observer value 0. First failed comparison returns 1,2,3 in comparison order. The guard is independent of §8.4.	Same typed, total comparisons; one existing equality branch supplies the nonzero fact across the distinct Copy binding.

Layer rule	After CHECK, expect ordinary C17 emission, strict C17 build and native value observation when later authorized. A rejected CHECK leaves later layers unrun; a backend rejection after CHECK leaves strict C17/native unrun. The paired reporter has a defined return value but the ordinary main is unit and discards it. Capture the emitted observer result with a separate C-side harness over the actual emitted callable when exposed, or mark native value observation unverified. For assert versions also verify that the three checked comparisons are executed on their actual values (or observe those values independently); assume mode or exit zero alone cannot certify any row.
Pair rule	Use identical inputs, options and depths across pairs. If guard reaches a layer and assert stops earlier at predicate checking or lowering, record the assertion-specific boundary. If both stop at an earlier shared operation, mark that operation and both observation layers pending. No regression claim follows from a changed oracle or version.
§7 overflow proof note	assert(a + b <= u8(255)) is outside the selected §8.4 predicate operands and computing a+b can already overflow for e.g. a=250,b=10. An IF around that same sum also evaluates the sum before testing. For unsigned u8 values, one sound preparation is room = u8(255) - b, then compare a <= room before computing a+b. The subtraction is total because b is between 0 and 255. The true branch entails a+b <= 255 by arithmetic reasoning and the false branch requires an explicit policy. An assert of a <= room is available only if every lawful execution already satisfies it; it cannot replace handling a legitimate out-of-range input. That preparation adds one intermediate value, one relational comparison, dependency on the same b and enough proof precision to connect a <= 255-b to the sum. This is an authored cost observation, with compiler proof acceptance and alternative surfaces unmeasured. The four locked controls need no such derived arithmetic just to observe the results.
```

### r01-route-assert.pank

```text
fn route(primary: bool, id: u8) -> u8 {
    let registered = id;
    if (primary) {
        if (registered == u8(37)) { id } else { u8(61) }
    } else {
        registered
    }
}

fn observe_route() -> u8 {
    let primary = u8(8) == u8(8);
    let secondary = u8(8) == u8(9);
    let on_register = route(primary, u8(37));
    let substitute = route(primary, u8(19));
    let bypass = route(secondary, u8(19));
    assert(on_register == u8(37));
    assert(substitute == u8(61));
    assert(bypass == u8(19));
    u8(0)
}

fn main() -> unit {
    observe_route();
    unit
}
```

### r01-route-guard.pank

```text
fn route(primary: bool, id: u8) -> u8 {
    let registered = id;
    if (primary) {
        if (registered == u8(37)) { id } else { u8(61) }
    } else {
        registered
    }
}

fn observe_route() -> u8 {
    let primary = u8(8) == u8(8);
    let secondary = u8(8) == u8(9);
    let on_register = route(primary, u8(37));
    let substitute = route(primary, u8(19));
    let bypass = route(secondary, u8(19));
    if (on_register == u8(37)) {
        if (substitute == u8(61)) {
            if (bypass == u8(19)) {
                u8(0)
            } else {
                u8(3)
            }
        } else {
            u8(2)
        }
    } else {
        u8(1)
    }
}

fn main() -> unit {
    observe_route();
    unit
}
```

### r03-lane-share-assert.pank

```text
fn lane_share(volume: usize, lanes: usize) -> usize {
    let divisor = lanes;
    if (lanes == usize(0)) {
        usize(0)
    } else {
        if (volume == usize(0)) { usize(0) } else { volume / divisor }
    }
}

fn observe_lane_share() -> u8 {
    let quotient = lane_share(usize(29), usize(6));
    let no_lanes = lane_share(usize(29), usize(0));
    let no_volume = lane_share(usize(0), usize(6));
    assert(quotient == usize(4));
    assert(no_lanes == usize(0));
    assert(no_volume == usize(0));
    u8(0)
}

fn main() -> unit {
    observe_lane_share();
    unit
}
```

### r03-lane-share-guard.pank

```text
fn lane_share(volume: usize, lanes: usize) -> usize {
    let divisor = lanes;
    if (lanes == usize(0)) {
        usize(0)
    } else {
        if (volume == usize(0)) { usize(0) } else { volume / divisor }
    }
}

fn observe_lane_share() -> u8 {
    let quotient = lane_share(usize(29), usize(6));
    let no_lanes = lane_share(usize(29), usize(0));
    let no_volume = lane_share(usize(0), usize(6));
    if (quotient == usize(4)) {
        if (no_lanes == usize(0)) {
            if (no_volume == usize(0)) {
                u8(0)
            } else {
                u8(3)
            }
        } else {
            u8(2)
        }
    } else {
        u8(1)
    }
}

fn main() -> unit {
    observe_lane_share();
    unit
}
```