## R — first meaningful result, P6 Release

固定済み `r01-route-guard.pank` は通常 CHECK → C17 → strict GCC C17/native の両最適化へ到達。CHECK と emit は exit 0、C17 原出力は 3,433 bytes。原 C17 の executable を `-O0`／`-O2` でそれぞれ build・実行し、別の C17 witness で原 C17 を直接 include して実際の emit 済み helper、guard observer、unit entry を呼んだ。両 witness の stdout は次の実値、stderr は空、exit 0。

```text
route=37,61,19 observer=0 unit-entry=0
```

```text
cd6bfac91d2037216bacfa7d6c4511d3dd0c257e2ab926ad8d79bff2b600ac1e  raw/r01-route-guard/emitted.c
fc8bf15a9ae08ef2c502cb4a79c97509cbab5f80e33ff83efee5c1196b31d255  raw/r01-route-guard/witness.c
6e2bbdf7d2879927edfa4f111c8f069faaccd8fb6e6be91a365c1018b4662455  raw/r01-route-guard/witness-run-O0.stdout
6e2bbdf7d2879927edfa4f111c8f069faaccd8fb6e6be91a365c1018b4662455  raw/r01-route-guard/witness-run-O2.stdout
```

元の C17 は書換えず保存。witness は原出力の `main` を同じ C translation unit 内で別名にして、そこにある helper と observer を呼ぶ。到達は固定 R01 guard の入力に限る。この通知時点で R03 guard、元7件 CHECK、追加 §7 は全層未実行。assert 対照の比較は P7 へ引き継ぐ。 [ACTUAL](https://github.com/wakairo/NewLang_Compiler/issues/2268#issuecomment-7702172194) · [固定 bytes／oracle](https://github.com/wakairo/NewLang_Compiler/issues/2268#issuecomment-7701014600)