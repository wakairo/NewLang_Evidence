# 関数境界・確保結果・段階Cの統合候補（Track C）

Compiler `9a483d431f39f4a5675724f19b1f47f875be832e`、tree `00b323a063e6bbb7e70a0659cbdf1a2ed89ff0a3`。関数境界と段階Cに、確保結果を `let` の位置で評価して後で消費する経路、Domainを含むsumの値の移転と借用 match を合わせた。

- ループで運ぶCopy値の収納位置が変わったときも、実元に関する順序付きの証拠を照合するように修復した。基点では通り、先行段階Cと先行統合では `P14-LOOP-PRECISION` だった既存 seed 1017 は、修復候補の全 `p2429_links_random` に含まれて成功した。 [初回の比較](first-check.json)
- 明示 Return では、結果0件の腕で型欄の unit と空欄を同等に扱う。値IDは両側とも0を要求する。Fが確認した `transfer.nl` の原形と明示 Return 2形の初回ログを保全した。修復後は原形、直接関数の明示 Return、中間関数の明示 Return、両方の明示 Return の4形を動かし、strict GCC 14.2／Clang 23.1.3、O0/O2、確保5条件の計80件で元の解放列が一致した。 [F の所見](https://github.com/wakairo/NewLang_Compiler/issues/2467#issuecomment-8012322998) · [初回観測](first-observations.json) · [修復後の実行](9a483d43-native.json)
- C の別 ASan ビルドで p2463／p2468／p2469 の関連4登録と、追跡入力2,399件が成功した。 [登録試験](c-asan-targeted.log) · [コーパス](c-asan-corpus.log)
- 統合を含む修復後も、既知4,000行の行別 TSV は段階C単独の `6f14dd49` とバイト単位で一致した。SHA-256 は `b9f4293053e32c64b06f36b849637a4a574d51a22135972d3cc6c9a53ef89c24`。native 805件、拒否期待1,199件の全件拒否、目的診断187件。 [統合集計](summary.json) · [共通の行別結果](../c-stage-c-6f14dd49/results.tsv)

ここで数えた対照は公開試験と既知の再構築集合による実測。独立Fと独立Rは公開する固定候補に対して別に確認する。
