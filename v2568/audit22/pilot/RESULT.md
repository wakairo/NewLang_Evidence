# 配列アクセスの根拠を検査と再監査で共有する小例

対象は Compiler main `fb131b48afbc9c6a2be9b7e0b4d6024c307fbc79` の GCC 14.2 Release（frontend-only）、バイナリ SHA-256 `f1106c27ecebea8aea411636e7c5c007b4891cf70d8d3409d1f2cf5ba8af04b9`。実装は [Pank](lookup.nl) と [C](reference.c)。両方とも同じように、呼出し中に生存し初期化済みの非NULL領域を読む。長さ0または範囲の外の添字なら0を返す。C呼出し境界での領域の生存・初期化は外部契約として扱う。

## 共有する根拠

| 事実 | 出所 | どの変更で確認し直すか |
| --- | --- | --- |
| 呼出し時の領域が空でない | `lookup` の最初の分岐 | 呼出しと空の場合の出口 |
| 戻り上限 is `len - 1` | `last_index` の非空の腕 | calleeの戻り契約・本文 |
| `index <= upper` | `lookup` のアクセスに入る辺 | 分岐、変数の更新 |
| 取得時と読取り時で長さが同じ | 同じ読取りspan。後続の `record_index` は別の局所変数だけを書く | 実引数・root、後続callの効果または領域の入替え |

`--audit-summaries` は `last_index` の結果の全体範囲と `record_index` の実仮引数 `state` への書込みを出す。`last_index` の戻り値と実引数長の関係を出さず、比較した7 callの `answered` は0。上の行と呼出しの関係付けはこの試行では明示している。通常の検査が実際に開いた本体の回数や、汎用の依存抽出を示す数字ではない。

## 観測

| 変更 | Pank CHECK / C生成 | 添字の64-bitモデル | 再監査に残す根拠 |
| --- | --- | --- | --- |
| 原形 | 成功 / 成功 | 範囲外の式は unsat | 外部領域契約 |
| 別の局所 `state` へ書く値だけ変更 | 成功 / 成功 | 同じ事実で unsat | 写し直した効果を照合し、外部領域契約は残す |
| 戻り上限を `len` に変更 | 両方が `SPAN-ELEMENT-BOUNDS` | sat | calleeの契約、分岐と読取り |
| 変更版の書込み効果の観測行を省いた対照 | 元の実装とは別の表示試験 | sat | 「不明」とし、効果と添字保証を残す |

その場で読める情報と外部契約を分けた結果は [通常](observations/delta.json) と [情報欠落対照](observations/missing-effect.json)。`delta.py` はこの固定例の観測値を使う試作。一般のコード解析や未審査の保証を自動採否する道具ではない。Z3が調べたのは同じ添字命題のビットベクトル化で、Cプログラム全体のメモリ保証や自動ソース検証の成績ではない。

原形と別局所変更は、各言語・各版のネイティブ33,282件で同じ期待値に一致（長さ0〜128、添字0〜256と `SIZE_MAX`）。本番のループは各版・言語で約663万呼出しを3回流し、checksumはすべて71,552,000。1回のCPU時間はCが約0.013〜0.018秒、Pankが約0.016〜0.022秒だった。同じ有効入力での小例の値。Pankには生成FFI境界の検査が含まれ、各言語の静的保証を作る人の時間、変更後の維持、独立監査の負担、通常入力での停止可能性の一般比較は未測定。

```bash
bash run.sh PATH_TO_NEWLANGC PATH_FOR_RESULTS
python3 delta.py PATH_FOR_RESULTS
python3 delta.py --omit-effect PATH_FOR_RESULTS
```
