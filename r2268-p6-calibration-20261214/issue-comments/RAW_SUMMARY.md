## R raw — P6 Release 実行記録

固定対象 `7152ab8822b6d50307454287baae3fefd4ed4539`／tree `1a50c44998c6c5f245ad9e8c6737f97c04c2483a`。GCC 14.2.0 の strict C17 Release（`-O3 -DNDEBUG`）で production units 33 個を一度 build し、exit 0。binary SHA-256 `e37b05f0cf788edd0b34c5e553379f5fb669d55262a7064ddb175625cef702bf`。公開 head の build blob 106件と入力・oracle 18件の hash を照合済み。最初の input metadata parser は表題ブロックをファイル一覧に含めて止まった。原本へ書き込む前の停止で、manifest と byte-count のブロックを分けて読み、再照合した。

### Guard controls

両方の通常 CHECK と named C17 emission は exit 0。各 O0／O2 の原 C17 build と実行、別 witness build と実行もすべて exit 0。原 C17 executable の終了と、witness が emitted helper・observer から読んだ実値を別に記録する。

#### r01-route-guard

- emitted.c 3433 bytes SHA-256 `cd6bfac91d2037216bacfa7d6c4511d3dd0c257e2ab926ad8d79bff2b600ac1e`
- witness.c 585 bytes SHA-256 `fc8bf15a9ae08ef2c502cb4a79c97509cbab5f80e33ff83efee5c1196b31d255`
- witness stdout O0/O2 各 39 bytes、双方 SHA-256 `6e2bbdf7d2879927edfa4f111c8f069faaccd8fb6e6be91a365c1018b4662455`

```text
route=37,61,19 observer=0 unit-entry=0
```

#### r03-lane-share-guard

- emitted.c 2924 bytes SHA-256 `c60bddfed73fea01e9f3f385d3395acfd9151f91a7245a446c1b0eb53cdd1592`
- witness.c 577 bytes SHA-256 `2802c6f391dca62d982e8ae58b3ff26d1d1f1de7f0515d2c7de3673895fc61bb`
- witness stdout O0/O2 各 41 bytes、双方 SHA-256 `7177d96dc5aa34c0aa0c0deaf7200ada8c26bd282ec4aaadfb8d579ebe0e7f3a`

```text
lane-share=4,0,0 observer=0 unit-entry=0
```

### Legacy and §7 CHECK

通常 `build/newlangc --check inputs/<fixed-file>` を各1回。次の全件が exit 3、stdout は空。各 block は stderr の原文と最終 LF を示す。

#### 01_route

2026-12-14T14:26:45Z · stderr 93 bytes · SHA-256 `f8b56b721c2e1cd9c8d09fe769593953065695f7af0d516ff8ff0a14fab1e03b`

```text
inputs/01_route.pank:11:5-11:11: error(semantic)[P3-UNKNOWN-CALLEE]: unknown semantic callee
```

#### 02_wrong_guard

2026-12-14T14:26:48Z · stderr 107 bytes · SHA-256 `90c997ecbc2e926125aeaeb95ae6fe5075efbb12d2c58e622d474647b9bb0cc8`

```text
inputs/02_wrong_guard.pank:11:5-11:50: error(semantic)[USIZE-DIVISION-ZERO]: usize divisor must be nonzero
```

#### 03_lane_share

2026-12-14T14:26:51Z · stderr 98 bytes · SHA-256 `56ae6b7276ee26152828562cd3c7187e3605c52a2ccbe92fb212ba114c4dc019`

```text
inputs/03_lane_share.pank:11:5-11:11: error(semantic)[P3-UNKNOWN-CALLEE]: unknown semantic callee
```

#### 04_meter

2026-12-14T14:26:54Z · stderr 138 bytes · SHA-256 `af25fc740b34ae4b5786644929eb02a08c584cfd50921a27d9b21bd2209d8e83`

```text
inputs/04_meter.pank:48:5-48:32: error(unsupported)[ALLOCATED-TARGET-PROFILE]: both trials require the same completed recursive nominal H
```

#### 05_escaped_loan

2026-12-14T14:26:58Z · stderr 126 bytes · SHA-256 `5b0656fa513d4bec80466c4e5a47ce9fa59d488771cf2174e062a52e378152f1`

```text
inputs/05_escaped_loan.pank:11:5-11:29: error(semantic)[P8-EXIT-DEPENDENCY]: surviving state depends on the ending loan scope
```

#### 06_pulse

2026-12-14T14:27:01Z · stderr 139 bytes · SHA-256 `9ac6714fdc42a6f397332a4f946a73ce09502043061b15ef5457c7d79f94ddd3`

```text
inputs/06_pulse.pank:3:5-13:6: error(precision)[P14-LOOP-PRECISION]: cyclic identity/dependency or memory correlation is not representable
```

#### 07_readonly_update

2026-12-14T14:27:04Z · stderr 134 bytes · SHA-256 `e516ecc8fa7cce89dc29651176d70fa7d71c7f1daf51c3273531f73555ca9ab3`

```text
inputs/07_readonly_update.pank:6:21-6:32: error(semantic)[P3-TYPE-MISMATCH]: argument semantic type does not match selected parameter
```

#### advance-position

2026-12-14T14:27:17Z · stderr 141 bytes · SHA-256 `4e1b41b3be66489c1e3f3328b85e11192c86505fe5fcdfa8359f8d5164f3793c`

```text
inputs/advance-position.pank:2:24-2:25: error(precision)[INTEGER-ARITHMETIC-PRECISION]: the integer arithmetic precondition cannot be proved
```

[ACTUAL](https://github.com/wakairo/NewLang_Compiler/issues/2268#issuecomment-7702172194) · [最初の実値照合](https://github.com/wakairo/NewLang_Compiler/issues/2268#issuecomment-7702273276)