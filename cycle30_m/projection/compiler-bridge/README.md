# 通常CHECKの内部結果から、3条件を保存して読み直す

対象は第30回のA2/B4候補 a138e84e370ce24eceada0b029e7325b43e520b4。e165edcdとa138e84eの通常の --audit-summaries は、need=true／falseで4通りとも同じ7行。growの定義はcollected=true、premises／effects／relationsは空、3呼出し比較の answered は0。既存の出力だけから条件、所有者、長さを復元できない。 [4通り共通の出力](audit-summaries.shared.jsonl)

## どこまで内部に残るか

| 内部地点 | 観測関係 |
| --- | --- |
| try_heap_array | 成功payloadに確保の評価済み長さを length_value として保存。試行の実引数位置を観測できる。 |
| 直和構築とOption MATCHの通過辺 | Grown のtagと、同じ辺のaffine payloadを対応づける。Moreはfreshのパッケージを使い、旧パッケージの release_heap とEndedを観測。Sameは元と同じパッケージ。 |
| 通常IFの到達辺と合流結果 | source_ifの評価済み bool を調べ、true側でMore／Same、false側でEnoughの辺を識別。内側のMATCH合流直後はtag別に長さ8／4を保持。 |
| 関数要約の収集・集約 | summary_add は本体の合流済み結果を relations_of に渡す。Relation はscalar範囲・scalar同値・tag／不在variant・順序で、HeapArrayの length_value やaffine payload identityを収集しない。relations_meet は無条件に残る共通部分を取り、この条件とownerを対応させる欄もない。 |

計装は識別子 old／want／need と Grown を持つ公開fixture向け。環境変数で有効になる診断出力を足した。判定、検査データの保存、所有権の発行、C17出力の手順は変更していない。固定比較で正例2本は通常CHECKとC17がa138e84eと一致し、生成Cは同じバイト列。短い元への添字6を含む負例2本は同じ診断で拒否され、既存出力を保持した。 [観測パッチ](trace-a138e84e.patch) · [入口の照合](parity.tsv)

## 実行になり得る3経路

| 条件 | 同じ到達辺で得た情報 | 出力を使う箇所 |
| --- | --- | --- |
| need=true、Option Some | More。構築時の結果payloadはfreshに対応し、旧payloadの終了を観測。長さ8を同じ確保のlength_valueから取得。 | index 6 |
| need=true、Option None | Same。構築時のpayloadは旧値そのもの。長さ4。 | index 3 |
| need=false | Enough。構築時のpayloadは旧値そのもの。長さ4。 | index 3 |

通常CHECKは到達しない腕も検査する。たとえば need=false のCHECKにも試行や解放のチェックが記録される。それらを実行したとは数えず、評価済みboolとIFの辺、必要な場合だけOptionのvariantの辺で絞った。各実行での割当・解放の観測は既存の [native対照](../../fixtures/README.md) を使った。 [needの原観測](need.trace.tsv) · [no-needの原観測](no-need.trace.tsv) · [選別した観測](observation.json)

raw IDはその解析world内の値。同一のchecked constructor内で、payloadと旧／新bindingを比較した。Optionの合流は別の代表値を発行するが、tagごとの長さは保持した。数値IDを別の解析worldやcallerの実識別子として移送しない。3行の allocation_region は全て0。HeapArrayの独立した実領域世代や別名・貸出状態の証明をこの記録から得ることはできなかった。

## 射影試作への受渡し

fixture用adapterが、実際に観測したtag・旧値と新値の区別・長さの元・終了状態を [保存射影](observed.summary.json) の三行に変換した。既存試作の同じ三行と一致。計測値4／8は確認に使い、射影の長さは実引数の長さ／要求値に相対化した。スキーマ、ABI、途中効果の完全性、必要な入口条件は、同じfixtureについて先に固定した契約から引き継いだ。CHECKログから一般の効果の完備性や署名を自動で認証する仕組みは加えていない。

producerと別のPythonプロセスが、本体を置かないディレクトリで保存射影・固定値・呼出し側状態を読み込んだ。合法添字3件を証明し、失敗／不要の短い旧領域への添字6を2件否決した。呼出し側から現行世代を得られない、要求長を得られない、保存射影の長さ関係が欠ける場合はそれぞれ不明に戻った。保存要約は出所欄を加えて737バイト。通常CHECKの入力形式、所有権ABI、別環境の保証発行は未実装。 [受信8対照](receiver.tsv) · [固定値](observed.pin.json)

## 再実行

保存済みの観測から、射影と受信を再実行する。Pankコンパイラーを起動する必要はない。

    output=$(mktemp -d)
    python3 project.py . "$output/projected"
    cmp observed.summary.json "$output/projected/observed.summary.json"
    cmp receiver.tsv "$output/projected/receiver.tsv"

観測から再実行するには、a138e84e370ce24eceada0b029e7325b43e520b4の隔離checkoutで観測パッチを適用し、既存のfrontend-only設定で newlangc をビルドする。このディレクトリで指定する。

    output=$(mktemp -d)
    python3 capture.py /path/to/instrumented/newlangc "$output/capture"
    python3 project.py "$output/capture" "$output/projected"
    cmp observed.summary.json "$output/projected/observed.summary.json"
    cmp receiver.tsv "$output/projected/receiver.tsv"
