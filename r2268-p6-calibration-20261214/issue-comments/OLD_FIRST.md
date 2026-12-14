## R FIRST — independent source and oracle lock

著者 `/root/r_pank_freeze_reach`、固定 `2026-12-14T10:52:14Z`。候補仕様の節、正負、達すべき層、値・状態と拒否の理由は自作 `oracle.tsv` に固定。compiler source、build、計測、他 track 成果の参照より前に記録する。すべて UTF-8、LF、最終 LF あり。各 fenced block 内が原本 bytes。

### SHA256SUMS

```text
dd1abd3b741da9684a289d2dfa52a32fd49035824f389775ed3eefb118fe20fe  01_route.pank
7cefd4d1fd8b24849273c914cb24f7e42c72fd6d14c3e03755d7cb40903829d8  02_wrong_guard.pank
aff900695abd208af0f8919761bbd06069078d746a361c99666b31af201efe35  03_lane_share.pank
2552302acb3b799abf422c1f4f4bd843bb7b903faa0d15182c9e558b2ce7f943  04_meter.pank
5daf853e0af376c68a03befbadbe61bfb9142f22ddac516ecbcf74bf5c0ca3b9  05_escaped_loan.pank
e33d92d262940c4442146491edef53284491704491f7181f4696d1942c1dbf81  06_pulse.pank
7ee63164535065eb7b33ed5c908871438aec27fde163159c11fef4149c8b38a2  07_readonly_update.pank
2d4f872aa1437586bfb0cb3efade55650276c022d3f202a18c0b15bb69ec1cad  oracle.tsv
59fd65718da0bbbe3691ee2ea4f5ce879bd937f75dc0e6de8f99096df4d6e878  LOCKED_UTC
```

### Byte lengths

```text
372 01_route.pank
272 02_wrong_guard.pank
419 03_lane_share.pank
1867 04_meter.pank
282 05_escaped_loan.pank
499 06_pulse.pank
311 07_readonly_update.pank
2169 oracle.tsv
21 LOCKED_UTC
```

### LOCKED_UTC

```text
2026-12-14T10:52:14Z
```

### oracle.tsv

```text
case	polarity	relevant frozen sections	author derivation and acceptance criterion
01_route	positive	4.2, 4.7, 8.4, 18.1, 19.1, 27.4, 28.1, 34.8	Strict C17 and native at O0/O2 in contracts=check. In call order route(primary,on-register)=37; route(primary,other)=61; route(non-primary,other)=19. The nested primary branch reads the copied id and returns the original id.
02_wrong_guard	negative	4.2, 5.4, 27.4, 34.7	CHECK must reject the division nonzero proof. The positive fact about spare does not prove anything about lanes or its immutable copy; the displayed call reaches 27/0. No C17/native.
03_lane_share	positive	4.2, 5.4, 8.4, 27.4, 34.7	Strict C17 and native at O0/O2 in contracts=check. 29/6 floors to 4; zero lanes returns 0; zero volume returns 0. The nested division on divisor uses the same already-evaluated lanes value proved nonzero by the outer guard.
04_meter	positive	3.2a, 4.2, 10.1, 13.8, 17.1, 17.4, 27.4, 34.3, 34.12	Strict C17 and native at O0/O2 in contracts=check. On each actual Some: active branch reads 46 from a pre-existing ordinary ref after replace; displaced old/current are (17,46) active and (17,17) inactive; each Some releases its source root, Domain and grant once. None is legal and proves no Some value. Hold native Some results pending unless emission or native observation demonstrates each asserted path executes. No forced allocation failure or allocator modification.
05_escaped_loan	negative	4.4, 10.2, 13.5a, 13.8, 27.4	CHECK must reject forwarding the copied ref outside loan scope. Both IF alternatives carry the same expiring dependency. Converting to ptr afterwards cannot repair a ref which already escaped. No C17/native.
06_pulse	positive	4.2, 5.3, 8.4, 19.1, 27.5-8, 34.9	Strict C17 and native at O0/O2 in contracts=check. One loop carries (sum,phase) through two continues, then breaks. First run 247->9->27 (mod 256), second 2->5->8. Continue preserves both captured outer identities, pulse and step.
07_readonly_update	negative	4.4, 11, 13.8, 17.4, 34.12	CHECK must reject the attempted replace for missing write capability. Copying the read loan and entering a true branch preserve read mode. No C17/native.
```

### 01_route.pank

```text
fn route(primary: bool, id: u8) -> u8 {
    let registered = id;
    if (primary) {
        if (registered == u8(37)) { id } else { u8(61) }
    } else {
        registered
    }
}

fn main() -> unit {
    assert(route(u8(8) == u8(8), u8(37)) == u8(37));
    assert(route(u8(8) == u8(8), u8(19)) == u8(61));
    assert(route(u8(8) == u8(9), u8(19)) == u8(19));
    unit
}
```

### 02_wrong_guard.pank

```text
fn units_per_lane(volume: usize, lanes: usize, spare: usize) -> usize {
    let divisor = lanes;
    if (spare == usize(0)) {
        usize(0)
    } else {
        volume / divisor
    }
}

fn main() -> unit {
    units_per_lane(usize(27), usize(0), usize(3));
    unit
}
```

### 03_lane_share.pank

```text
fn lane_share(volume: usize, lanes: usize) -> usize {
    let divisor = lanes;
    if (lanes == usize(0)) {
        usize(0)
    } else {
        if (volume == usize(0)) { usize(0) } else { volume / divisor }
    }
}

fn main() -> unit {
    assert(lane_share(usize(29), usize(6)) == usize(4));
    assert(lane_share(usize(29), usize(0)) == usize(0));
    assert(lane_share(usize(0), usize(6)) == usize(0));
    unit
}
```

### 04_meter.pank

```text
struct Meter { level: u8 }

fn reset_meter(active: bool) -> unit {
    match try_allocate_one<Meter>() {
        None => { unit },
        Some(grant) => {
            let OneBacking { allocation, raw } = grant;
            let empty = into_slot<Meter>(raw);
            let life = lifetime_domain();
            let root = loan_read(life) { |stable|
                initialize(empty, Meter { level: u8(17) }, stable)
            };
            let address = root;
            let old = loan_read(life) { |outer|
                if (active) {
                    loan_read(life) { |inside|
                        let target = ref_from_ptr(write, address, outer);
                        let observer = ref_from_ptr(read, root, inside);
                        let previous = replace(target, Meter { level: u8(46) });
                        let updated = read(observer);
                        assert(updated@level == u8(46));
                        previous
                    }
                } else {
                    let observer = ref_from_ptr(read, address, outer);
                    read(observer)
                }
            };
            let current = loan_read(life) { |stable|
                let observer = ref_from_ptr(read, address, stable);
                read(observer)
            };
            let expected = if (active) { u8(46) } else { u8(17) };
            assert(old@level == u8(17));
            assert(current@level == expected);
            let empty_again = loan_exclusive_read(life) { |ending|
                destroy(address, ending)
            };
            let full_raw = erase_slot<Meter>(empty_again);
            finalize_domain(life);
            deallocate(allocation, full_raw);
            unit
        },
    }
}

fn main() -> unit {
    reset_meter(u8(3) == u8(3));
    reset_meter(u8(3) == u8(4));
    unit
}
```

### 05_escaped_loan.pank

```text
fn remember(flag: bool) -> ptr<u8> {
    let local = u8(53);
    let escaped = loan_read(local) { |borrowed|
        let alias = borrowed;
        if (flag) { alias } else { borrowed }
    };
    ptr_from_ref(escaped)
}

fn main() -> unit {
    remember(u8(1) == u8(1));
    unit
}
```

### 06_pulse.pank

```text
fn accumulate_pair(base: m8, pulse: m8) -> m8 {
    let step = pulse;
    loop (sum = base, phase = u8(0)) {
        if (phase == u8(0)) {
            continue(sum + step, u8(1));
        } else {
            if (phase == u8(1)) {
                continue(sum + pulse, u8(2));
            } else {
                break sum;
            };
        };
    }
}

fn main() -> unit {
    assert(accumulate_pair(m8(247), m8(18)) == m8(27));
    assert(accumulate_pair(m8(2), m8(3)) == m8(8));
    unit
}
```

### 07_readonly_update.pank

```text
fn clear_counter(reset: bool) -> unit {
    let counter = u8(12);
    loan_read(counter) { |view|
        let copied_view = view;
        if (reset) {
            replace(copied_view, u8(0));
        } else {
            unit
        }
    }
}

fn main() -> unit {
    clear_counter(u8(3) == u8(3));
    unit
}
```