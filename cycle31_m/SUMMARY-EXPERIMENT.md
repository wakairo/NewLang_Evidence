# 条件付き所有者関係の保存量と、通常の関数要約

第31回の基線 `677dd17f97d34cbd6e2dc51e4d7571594906e103` で、条件1・2・4・8の保存量を調べた。独立ownerは条件ごとに別のslotを替える。一つのownerの形は、条件が成立するたびに同じslotへ別の実元を順番に移し、その前にいた元を終える。いずれも合成した置換契約である。第30回の保存関数でJSONへ書き出し、別のPythonプロセスに本体のない作業場所から読ませた。 [前回の保存関数](https://github.com/wakairo/NewLang_Evidence/blob/77f7c921d7a1a951d3115329e7d8c82d4bfdaa78/cycle30_m/projection/producer.py) · [今回の生成と受信](projection/measure.py) · [全数値とハッシュ](projection/result/results.tsv)

## 保存量と証明の損失

| 条件 | 独立・slot別（B） | 同じowner・到達辺列挙（B） | 同じowner・置換順を保存（B） |
| ---: | ---: | ---: | ---: |
| 1 | 296 | 367 | 292 |
| 2 | 363 | 525 | 359 |
| 4 | 497 | 1,599 | 493 |
| 8 | 765 | 28,539 | 761 |

JSON全体のUTF-8バイト数を計った。3方式とも、全条件の組合せで、各対象の最終有効添字と、返った実元および終了した元の列を検査して、未証明は0だった。現在の長さを越える添字と別の結果に属する貸出しも対照に入れた。記録する条件と置換順が同じなら、この直列の形では到達辺ごとの全結果を重複して保存せずに同じ回答を得られる。任意の条件付き効果の合成や一般の計算量はこの実測の範囲外。 [受信実装](projection/receive.py) · [保存した到達辺256通り](projection/result/same_owner-8-per_exit.json) · [同じ形の順序付き保存](projection/result/same_owner-8-ordered.json)

共通の長さ下限4だけを保存すると、8条件で独立側は250 B、同じowner側は235 Bになる。次の表は、完全な関係を使えば成立する呼出し側の問い合わせのうち、情報を省くと成立を示せなくなる件数。元と終了は、同じ結果に対する一つの問い合わせとして数えた。分母は、説明対象のslotと到達する条件の組合せの積。 [全問い合わせ集計](projection/result/results.tsv)

| 条件 | 独立・範囲 | 独立・元と終了 | 同じowner・範囲 | 同じowner・元と終了 |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 1/2 | 2/2 | 1/2 | 2/2 |
| 2 | 4/8 | 8/8 | 3/4 | 4/4 |
| 4 | 32/64 | 64/64 | 15/16 | 16/16 |
| 8 | 1,024/2,048 | 2,048/2,048 | 255/256 | 256/256 |

## 通常の検査と識別子

| 固定入力 | CHECK / 名前付きC17 | 通常の要約監査 |
| --- | --- | --- |
| 旧名のneed／no-need | 0 / 0、各1本 | 対象比較0/4回答、relations空 |
| 型・variant・関数・局所を改名したneed／no-need | 0 / 0、各1本 | 対象比較0/4回答、relations空 |
| 公開relay | 0 / 0 | 対象比較0/4回答、relations空 |
| 前回の本文なしcaller | 3 / 3 | `P3-UNKNOWN-CALLEE`、既存の名前付き出力を保持 |

監査の比較件数はログの比較記録数。実行時の呼出し回数とは別。need／no-needの4本は、通常の定義検査の記録でも、要約だけを使う試行が拒否され、本文を利用する試行が成功した。relayは通常両入口を通り、定義の試行ログには拒否された試行も残る。 [通常入口・監査・定義試行の原記録](baseline-audit/results.json)

通常検査の公開ルートはこの改名を扱えた。第30回の取り出し用計装は、型 `Grown` と局所 `old`、`want`、`need` の文字列で観測位置を絞る。現mainの `Relation` は結果位置、scalar範囲・同じCopy・順序、variantを扱い、HeapArrayの元／世代と長さの条件付き対応を表さない。通常の収集と合流にもその欄はない。今回の合成形式の保存・再読込みは、通常要約や本体なしPank CHECKへの統合とは別の到達点。 [前回の計装](https://github.com/wakairo/NewLang_Evidence/blob/77f7c921d7a1a951d3115329e7d8c82d4bfdaa78/cycle30_m/projection/compiler-bridge/trace-a138e84e.patch) · [通常のRelation](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/src/function_summary_internal.h#L21-L31) · [収集](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/src/function_summary_internal.h#L468-L516) · [合流](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/src/function_summary_internal.h#L568-L589) · [通常要約への格納](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/src/function_summary_internal.h#L772-L813)

§28.8の将来要約には、同じ実条件に対する実出所、現在長、終了、呼出し後状態と完備な効果を残す。有限の既知な呼出しで必要な情報は、公開裁定と同じ到達辺の規則で定義できる。この試作で使う `actual`、`fresh` とslot番号は合成契約に対する相対名。コンパイラのworld内の数値IDを、別環境で検証できる世代の証拠として扱わない。 [公開裁定](VERDICT.md) · [§28.8–9](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/docs/reference/NewLang_v0_spec.md#L8401-L8426) · [現行の本体利用を認める§34.8/E8](https://github.com/wakairo/NewLang_Compiler/blob/677dd17f97d34cbd6e2dc51e4d7571594906e103/docs/reference/NewLang_v0_spec.md#L8956-L8962)

## 復元

このフォルダーをscratchへ置き、`sha256sum -c SUMMARY-SHA256SUMS` を実行する。 `python3 projection/measure.py projection/replay` の後に `diff -qr projection/result projection/replay` で再生を照合できる。シリアル化は第30回の関数を収録し、コンパイラを使わず再生できる。

通常の監査は固定コンパイラに `python3 baseline-audit/observe.py /path/to/newlangc` を実行して再現する。使用したバイナリはGCC 14.2.0、CMake 3.31.10、Debug `-O0`、frontend-only。SHA-256は `9234c248dc86f7f3c05b450d3e95bc0658370f082546e0d337029bf378eefddc`、生成時のsource identityは `sha256:2ab869a6a8dff2a0ab41dbc5026a92f16499c2f05a7e1f7a83b62b691d2a8c05`。固定コミットの `CMakeLists.txt`、`cmake`、`src`、`include` を隔離配置し、テスト用 `include(CTest)` の前までにある通常のnewlangcターゲットをビルドした。設定は `-DCMAKE_C_COMPILER=gcc-14 -DCMAKE_BUILD_TYPE=Debug -DCMAKE_C_FLAGS_DEBUG=-O0 -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=OFF`、ビルド対象は `newlangc`。
