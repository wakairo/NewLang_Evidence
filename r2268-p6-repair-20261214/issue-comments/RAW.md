## R raw — P6 repair head

head `42be234568e36740d4bb4e485976f1cd233be7cf`、tree `c220b3b9a513c0e8446fba15f107e84a4d99be35`、規範 `spec-minus-0.8`／`e634cdad8b9e307252f7b80fc28ae222804b8112`。Cloud GCC 14.2.0 strict C17 Release `-O3 -DNDEBUG`、production units 33個を1回 build、exit 0。compiler binary SHA-256 `b77dc32d61ebf892aa74f76170fafa737acc0da4b73c70ad6247365adf0b8ce8`。固定 build blob 106件と入力 manifest を照合した。

### CHECK、C17、strict C17/native に到達した3入力

CHECK／named emit、原 C17 と別 witness の build／run は全組合せ exit 0。witness は emitted helper と同じ translation unit 内で実際の演算結果を読み、通常 unit entry の終了と別に報告した。

#### repair-block-batch

- C17 3722 bytes SHA-256 `a5b307c0464b62e4549fce77f1160e83a4269fe4ac54cfe880d2de1b745d08d0`
- witness 588 bytes SHA-256 `15b39bcd172ae559a3edae2fe88f10dd573915ccc26f304788bcf9c3246921a8`
- O0/O2 stdout は各 36 bytes SHA-256 `61b60bc3ea63006ca4ac94a14664677f9c82b5be87eea8edf7df81d5a1a94291`

```text
block=5,3,0 observer=0 unit-entry=0
```

#### repair-result-batch

- C17 5305 bytes SHA-256 `3da6d871510cd3e5d809ce55d6348494c7f5324e46fb7b55c0b4c661cd153e09`
- witness 836 bytes SHA-256 `81a02110e305396e0d492617ede37b121830bd69f6e467b431ef5d4a5414094b`
- O0/O2 stdout は各 41 bytes SHA-256 `7c549d646a54f4c9be0a434e3adfb279dceb64db26dae6a0434a21a0ac63a7b1`

```text
result=4,10,0,71 observer=0 unit-entry=0
```

#### r01-route-guard

- C17 3433 bytes SHA-256 `cd6bfac91d2037216bacfa7d6c4511d3dd0c257e2ab926ad8d79bff2b600ac1e`
- witness 585 bytes SHA-256 `fc8bf15a9ae08ef2c502cb4a79c97509cbab5f80e33ff83efee5c1196b31d255`
- O0/O2 stdout は各 39 bytes SHA-256 `6e2bbdf7d2879927edfa4f111c8f069faaccd8fb6e6be91a365c1018b4662455`

```text
route=37,61,19 observer=0 unit-entry=0
```

### 意図した静的拒否2件と追補の安全な不達

#### repair-wrong-divisor

CHECK 2026-12-14T15:00:37Z、exit 3、stdout 0 bytes、stderr 111 bytes SHA-256 `bfb09524ef3033ab17c58bc0b9f075c88e34eee0f8b279224932b7ed4e1ba602`。named emit exit 3、stderr は CHECK と同じ SHA-256、stdout 0 bytes・対象 C17 path 未作成。

```text
inputs/repair-wrong-divisor.pank:7:5-7:49: error(semantic)[USIZE-DIVISION-ZERO]: usize divisor must be nonzero
```

#### repair-normal-join

CHECK 2026-12-14T15:00:40Z、exit 3、stdout 0 bytes、stderr 128 bytes SHA-256 `0c5ec383178d3fef712bee70adbde649c4114c14af2c260e7daa18b5ebdd303c`。named emit exit 3、stderr は CHECK と同じ SHA-256、stdout 0 bytes・対象 C17 path 未作成。

```text
inputs/repair-normal-join.pank:8:11-8:12: error(precision)[USIZE-DIVISION-NONZERO]: the evaluated divisor needs a nonzero proof
```

#### repair-order-width

CHECK 2026-12-14T15:02:16Z、exit 3、stdout 0 bytes、stderr 128 bytes SHA-256 `58997fcbff39c26358232ec55a01d06139bff670e6797966c78b99d40818e700`。C17 発行を実行していない。

```text
inputs/repair-order-width.pank:4:33-4:34: error(precision)[USIZE-DIVISION-NONZERO]: the evaluated divisor needs a nonzero proof
```

[ACTUAL](https://github.com/wakairo/NewLang_Compiler/issues/2268#issuecomment-7703226736) · [FIRST](https://github.com/wakairo/NewLang_Compiler/issues/2268#issuecomment-7703238815) · [最初の実値](https://github.com/wakairo/NewLang_Compiler/issues/2268#issuecomment-7703306665) · [追補固定](https://github.com/wakairo/NewLang_Compiler/issues/2268#issuecomment-7703365219) · [追補不達](https://github.com/wakairo/NewLang_Compiler/issues/2268#issuecomment-7703389044)