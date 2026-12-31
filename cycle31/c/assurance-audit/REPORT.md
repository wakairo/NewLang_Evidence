# 第31回副線1 · 区間台帳の実変更で保証を追跡

試行27から28へのヘルパー抽出で、TX_READ側とCOMMITの事前検証側の加算の**通常CHECKで使える根拠が失効**した。共有された式は1箇所、追跡した旧義務は2用途。失効を維持とした件数は **0/2用途（0/1式）**。試行29は両オペランドの上限を局所的に証明し直し、試行52でもその根拠を維持した。試行28の拒否は証明の精度不足で、公開ABIから到達する加算で実際にあふれるという所見はない。

## 元の候補と検査環境

保全記録 `da4bb543a3db8a3dedcf058b48ce3db2e555cf03` のtarをコミットのバイト列から読み、公開 `SHA256SUMS` と照合した。アーカイブは `1a148a3c4ffa24d2ed85afd3a1bc8c74744230a21b06dfa29628928b1e76efd5`。選定した四候補ではreplyの文字列をUTF-8に戻したハッシュ、replyの候補SHA、公開feedbackの候補SHAが三者一致した。候補52は受理から受理へ移る対照。9は判定集計に含めない。 [公開保全](https://github.com/wakairo/NewLang_Evidence/tree/da4bb543a3db8a3dedcf058b48ce3db2e555cf03/cycle31/c/experiments/cycle30/recovery-ledger) · [候補照合](source-index.json)

| 試行 | 候補SHA-256 | 通常CHECK・Cライブラリ生成 | 公開の再実行 |
| --- | --- | --- | --- |
| [27](sources/trial-27.nl) | `25ae1684f63b832e0226979b09fec712295906849c678ce1b3144c656e6ff49a` | 0・0 | 21/21 |
| [28](sources/trial-28.nl) | `34eb2a8c70cc3501d2147277f53ba6d1bb60bd76181e5a2ae4916296d650511e` | 3・3、`USIZE-ADDITION-PRECISION`、181:47 | 未実行 |
| [29](sources/trial-29.nl) | `1ac0a1635f49ef1e79aa6abe21836cf11e46b4eea262bac30de4aa7a72b64a9f` | 0・0 | 21/21 |
| [52](sources/trial-52.nl) | `5ead462d77af4a1917b9cd2726f8170b80574f13c180a32dc54f7104f01e879b` | 0・0 | 21/21 |

公開feedbackのWSL実行ファイルは `ae3d14fcc666f100cb4a41f2c1bf083da44eb7f08fb9c0752c956454c08bb45c`。再実行は公開キットが同じ固定ソース `e165edcdaee105632f821ff88d74baec78dddc5b` の較正版として示す `<fixed-Pank-frontend>`（SHA-256 `2f8fe83611120b89be75e1074b21276c118a263481d486e32bfb49d75d8cfca6`）を使用し、GCC 14.2.0で実行した。実行ファイルの差と、公開feedbackの成否・診断が再現したことを別々に記録した。 [較正版の根拠](kit/VALIDATION.md) · [27](public-27/result.json) · [28](public-28/result.json) · [29](public-29/result.json) · [52](public-52/result.json)

受理した各候補・各構成で27シナリオ、1,974観測がすべて一致した。公開キットの厳格C17とASan＋UBSanのそれぞれで照合した。28のライブラリ生成を別に呼び、未作成の `.c/.h` が作られず、既存の双方がバイト単位で残ることを確認した。 [出力保全](rejected-export/result.json)

さらに公開契約から期待を手で定めた3シナリオを、受理した各候補の両構成で実行した。255＋255の254、254＋2の不在、順序付きEXPECTとCOMMIT後の値、最後の8番目のレコード、9番目の拒否、EXPECT失敗後に残る取引と未発行の受付、4領域それぞれの長さ不一致を照合した。18実行・204観測が一致。公開キットのCドライバでABIと出力計画を検査し、期待値の生成に公開採点器のモデルは使っていない。 [独立の期待値](replay_witness.py) · [原観測](witness-results.json)

## 義務別の判定

個票の単位は「変更区間と一つの用途または観測義務」。維持5、再証明2、失効2、不明1。試行28でも範囲の根拠が残る2件は局所ソースの命題。候補全体のC17やnative保証へ転用していない。維持した旧証拠は同じ実引数・アクセス・到達条件を確認し、失効した旧証拠は新たな形式引数に適用できるかを確認した。 [個票](obligations.tsv) · [集計](summary.json)

- **27→28の維持。** `staged_value` と `staged_conflict` の引数バイトの読出しは、それぞれガード後の `0 <= i < 8`、`p=36+4*i` から `p+3 <= 67`。768バイトの同じRAM spanを使い、`get_ram` 自身の長さ検査も不変。呼出先の加算の型や範囲に依存しない。 [27の走査](sources/trial-27.nl#L174-L193) · [28の走査](sources/trial-28.nl#L192-L207) · [28の事前検証](sources/trial-28.nl#L226-L237)
- **27→28の失効。** 27では両ループとも同じ局所世界で `value < 256` と `get_ram` 由来の `arg <= 255` が加算にそろう。28では抽出した `staged_apply` の汎用 `arg: usize` に後者を利用できない。既存記録と再実行が右辺 `[0,18446744073709551615]`、左辺 `[0,255]` を示す。式の文字列と呼出し元のbyte型だけを照合すると、同じ失効を両用途で見逃す。 [27の加算](sources/trial-27.nl#L183-L194) · [27の事前検証の加算](sources/trial-27.nl#L219-L255) · [28の形式引数と式](sources/trial-28.nl#L175-L181) · [診断](public-28/pank-check.log)
- **28→29の再証明。** 両用途を受けるヘルパーの同じADD辺で `arg < 256` を明示し、数学的な和は最大510、剰余の除数は256。実呼出しの `arg` は `get_ram` の1バイトまたは0。ループ値も開始時のbyte、SETのarg、ADDの剰余、CLEARの0、または前値なので、新条件は到達する仕様上の分岐を狭めない。27のCOMMIT側で省略されていたキー判定は、既存の `staged_covers` で真を確認した後に同じ条件を通る。EXPECTは比較して次へ進むためADDに入らない。 [29の新しい根拠](sources/trial-29.nl#L172-L188) · [byteの読出し](sources/trial-29.nl#L3-L9) · [事前検証の接続](sources/trial-29.nl#L226-L256)
- **29→52の維持。** EXPECTの早期ReturnはADDへの経路に入らず、両byteのガード、加算式、両用途の接続が残る。別の義務として、物理計画がinactive側の512オフセットを一度ずつ書き、selectorを最後に一度変更する根拠も同じ。 `write_entry` の最大出力添字は `16+3*512+2=1554`。この分類は計画の配置と順序に限る。 [52の加算](sources/trial-52.nl#L175-L188) · [52の呼出し](sources/trial-52.nl#L194-L210) · [検証側の呼出し](sources/trial-52.nl#L231-L260) · [29の計画](sources/trial-29.nl#L698-L715) · [52の計画](sources/trial-52.nl#L733-L749)
- **不明。** 28のABI実行時の観測は、通常CHECKとC17生成で止まるため得られない。27・29・52の動作試験の成功を28へ移していない。条件付きの動作実証および個別のソース照合として記録し、21保証群の再査読やコンパイラの一般的な監査機能の実装は今回の確認範囲外。

## 同じ公開試験の再実行

固定バイナリを検証し、既存の結果を上書きしないよう別ディレクトリを使う。独立の3シナリオは、直前に生成された厳格C17とASan＋UBSanの実行ファイルを対象にする。

```sh
watchdog_compiler=<fixed-Pank-frontend>
sha256sum "$watchdog_compiler" sources/trial-{27,28,29,52}.nl
watchdog_output=$(mktemp -d "$PWD/replay.XXXXXX")
for attempt in 27 28 29 52; do
    env -u PANK_PILOT_OPENAI_KEY PYTHONDONTWRITEBYTECODE=1 python3 kit/grade.py pank \
        "sources/trial-$attempt.nl" "$watchdog_output/public-$attempt" \
        --stage 3 --compiler "$watchdog_compiler"
done
PYTHONDONTWRITEBYTECODE=1 python3 replay_witness.py "$watchdog_output"
```
