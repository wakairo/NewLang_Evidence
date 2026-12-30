# 後続候補のC再照合

[#2647](https://github.com/wakairo/NewLang_Compiler/pull/2647) の固定HEAD `69cc052fc31968c01a4bb8beadd3fb9a7aa6d9f9` の生産ソース・試験・corpusは、Pの固定 `3e45dffa958d2db893b1f6a4554e1435d24bbeea` と一致する。Cは固定PのGCC 14.2 Release frontend-onlyを使った。 [完全SHAと指紋](refs-and-binaries.txt)

- Fの規範内の追加正例 `inline-return-one.nl` を、固定557eでは両入口 `CUSTODY-MATCH-CONTINUATION` で拒否し、既存出力を保全。固定3eでは通常CHECK・名前付きC17が通過し、GCC C17 O2で実確保時は2 bytesを一度解放し、確保失敗時は解放せず通常の空腕へ進んだ。 [旧CHECK](old-check.log) · [旧C17](old-emit.log) · [確保](normal.log) · [確保失敗](first-oom.log) · [MとFの固定原本](https://github.com/wakairo/NewLang_Evidence/blob/9c9581d66e2711dcf87f58f6e26dd9ed2c8d765e/cycle27_m/supplement/README.md)
- 固定18組はptr18/18、HeapArray17/18。HeapArray 15は既存Deferred。固定ペアの行別TSVは先行候補のC観測と比較できる。Mの対照はGCC 14.2とClang 23.1で各52件の実値・確保失敗の列が一致した。 [ペアの個票](paired.tsv) · [入口](m-checks.json) · [実行](m-native.json) · [先行C観測](https://github.com/wakairo/NewLang_Evidence/tree/774654d888562f55d36fb0c9cd4bfa5538265c8d/cycle27/c-final-owner-candidate)
- 以前の固定入力・観測差分で本体非参照を再測定した。通常受理421本、本体非参照のみで十分な入力411本、通常判定・先頭診断差0。 [再測定](body-observer-summary.tsv) · [観測器と入力](https://github.com/wakairo/NewLang_Evidence/tree/71785eae2952a53df18a819a1ad795090f206c99/cycle27/c-body-observer)
- Pは独立の11正例と4目的拒否を両入口で照合。通常とASan＋UBSan、GCC／Clang、O0/O2を合わせた224件と追跡3,042本に合格。 [Pの固定証拠](https://github.com/wakairo/NewLang_Evidence/tree/37795d19353d517b9afefe961865baf48e9014be/cycle27/p-owner-worlds/mixed-match)
