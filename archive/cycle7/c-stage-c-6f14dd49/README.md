# 段階Cの read-only 合流候補（Track C）

Compiler 候補 `6f14dd4909cad6e5012e33bc302265f38728cc52`、tree `a9875d1fa1ad35b2c5fb39b3c6acff973fab6b61`。基点は修復済みの通常関数候補 `5377f2cf6e3c21eb0f9ee04bd9470cf09aa9f762`。固定台帳の順序と原本3,837件の SHA-256 を確認し、同じ通常CLI、GCC 14.2 strict C17 O0、同じ既存ランナーで比較しました。入力のない oracle 上限163行は台帳に残しています。 [固定台帳](../b-join-baseline/README.md) · [直前基点](../c-call-5377f2/README.md)

| 観測 | 基点 | 候補 |
| --- | ---: | ---: |
| 正例が native 到達 | 670 / 2,638 | 805 / 2,638 |
| 正例が CHECK で精度停止 | 1,968 | 1,833 |
| 拒否期待が CHECK exit 3 | 1,199 / 1,199 | 1,199 / 1,199 |
| 拒否期待が目的診断 | 137 | 187 |
| 拒否期待が手前の診断 | 1,062 | 1,012 |

- 新たに native まで通った135件のうち、126件には値の assert が293個あり、残り9件は正常終了を観測しました。既存670件の生成C17、native exit、出力はすべて同一でした。 [比較](comparison.json)
- 新たに到達した目的診断は Domain 不一致16件と寿命終了34件。既存の目的診断137件も維持しています。 [行別結果](results.tsv) · [変化263行](changed-rows.tsv)
- 最初の実確保結果で行き先を変える IF、値 MATCH、Some/None、field から取り出した link の試験を、C の ASan ビルドでも実行して成功しました。追跡入力2,394件の終了コードと先頭診断も一致しました。 [ASan 登録試験](c-asan-p2469.log) · [ASan コーパス](c-asan-corpus.log)
- B #2456 の古いリンクと再確保の原本7件を blob で照合しました。正常4件は両頭で GCC O0/O2 の7確保条件を実行でき、assert と解放列が各頭56/56一致しました。拒否期待の3件は両頭とも CHECK の `P3-UNKNOWN-PROVENANCE` で停止し、目的の寿命診断には未到達です。実行時番地の再利用はこの測定の判定項目に含めていません。 [原本](https://github.com/wakairo/NewLang_Evidence/tree/a928db39fdfbd81a696ef63e5a6fb6175ccdae4b/b2456/pairs) · [CHECK](known-case3-check.json) · [正常実行](known-case3-native.json)

これは既知の再構築集合を使った C の固定再測定です。独立Rの凍結入力での到達は別に測ります。

## 全件回帰で見つかった差

GCC Debug・LLVM 23.1.3 の全1,709件を流し、既存の `p2429_links_random.integration` のみ失敗しました。変わったのは既存正常入力 `seed-1017` のループのCHECKです。別々の収納先にある同じ参照の出所を照合できる修復を後続候補に適用しました。 [先行候補の全件ログ](gcc-ctest-red.log) · [修復候補の対照](../c-integrated-9a483d43/README.md)
