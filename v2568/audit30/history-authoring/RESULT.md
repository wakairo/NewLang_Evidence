# 第30回の高難度・履歴試験

レベル4と5はいずれもC/Pank各1件が全通過しました。4件総額は$0.06494450。固定分岐を終了し、それまでの入力で上端は見つかりませんでした。今回は初回の1組を、確定した状態をキーごとに何世代もさかのぼりながら、編集中の処理を巻き戻す変更に置きます。 [レベル5の確定結果](https://github.com/wakairo/NewLang_Evidence/blob/74ea4da5211c0d7f3547f186745046495e3f2a01/cycle30/c/change-authoring-level5/RESULT.md) · [#2568の記録](https://github.com/wakairo/NewLang_Compiler/issues/2568#issuecomment-8219912656)

同じ論理状態のPUT、別キーや別バンクの公開、試行、途中で失敗した更新は対象キーの履歴を進めません。削除と再作成の間の欠損状態は履歴に残ります。条件付き採用では、遡ったタグと値をBで照合し、現在のAが保たれることも別に照合します。採用直前に旧状態を保存する32バイトを確保できなければ、準備済みの両バンクを破棄し、応答済みのスロットを残して、索引・履歴・リビジョンを保持します。この遅い失敗は、次の条件付き採用の成否でも検証します。

初回課題の正常参照はC1,022行とPank1,118行。深さ15を実際に参照する最長64フレームの系列を含む、88系列と1,153入力／確保失敗組を固定しました。CとPankの厳格C17・ASan＋UBSanの各構成で1,153/1,153、計4,612観測が一致し、応答・所有者履歴の指紋も一致しました。深さ15を取得して採用できた9観測、採用直前の確保失敗29観測を含みます。深さ1は有償実行しない軽い参照で、同じ88系列に対して各980/980です。CはGCC14.2.0、Pankは無変更の実main e165edcdaee105632f821ff88d74baec78dddc5b の通常CHECK・C17生成に対応する実行ファイル 2f8fe83611120b89be75e1074b21276c118a263481d486e32bfb49d75d8cfca6 を使用しました。 [観測と指紋](machine-observations.json) · [観測範囲](coverage.json)

| 誤実装対照 | 選んだ入力／確保位置で正常参照と異なる組数 | フレーム削除で縮めた反例 |
| --- | ---: | ---: |
| 履歴を読まず現在値を選ぶ | 18/57 | 2フレーム |
| 削除から再作成の間の欠損を飛ばす | 15/45 | 4フレーム |
| 対象キーが変わらなくても進める | 33/78 | 4フレーム |
| 試行・途中失敗の準備状態を記録する | 16/46 | 3フレーム |
| 最終確保が成功する前に履歴を変える | 2/44 | 4フレーム、14番目の確保で失敗 |

対照5件はいずれも両言語でコンパイルを通り、外部結果と所有者の履歴の両方に同じ差が出ました。最後の対照では当該フレームの状態は正常・誤版とも3ですが、次のガードが誤版だけ成功します。 [照合済みの反例](matched-witnesses.json)

正常参照の編集応答と同形式の検索・置換を鍵なしで組み立て、返却物から両言語のソースを復元しました。参考JSONはC9,093 bytes、Pank15,849 bytes。モデルのトークン数はここから確定できません。両言語で同じ出力上限8,192を置き、形式や出力打切りは仕様上の欠陥と分けます。初回2要求の予約例は$0.201805、今回上限$0.45、既存通算$18、期限2026年12月31日JST末です。準備時の課金APIは0件です。 [作業量と予約例](edit-sizing.json) · [固定手順](OWNER-WSL.md)

## 機械検証の再現

GCC14と上記Pank CLIを使い、このディレクトリから新しい出力先で実行します。

```bash
sha256sum -c SHA256SUMS
python3 machine.py 16 c /tmp/pank-history-good-c
python3 machine.py 16 pank /tmp/pank-history-good-pank --compiler /path/to/fixed/newlangc
python3 controls.py 16 c record-before-late-allocation /tmp/pank-history-early-journal.c
python3 machine.py 16 c /tmp/pank-history-early-journal-c --candidate /tmp/pank-history-early-journal.c --case-filter 'late-packet-poison|guarded-publish-becomes'
python3 controls.py 16 pank record-before-late-allocation /tmp/pank-history-early-journal.nl
python3 machine.py 16 pank /tmp/pank-history-early-journal-pank --candidate /tmp/pank-history-early-journal.nl --case-filter 'late-packet-poison|guarded-publish-becomes' --compiler /path/to/fixed/newlangc
```

最後の誤実装は両言語とも44組中42組一致で、最初の外部結果差は遅い確保を落とした位置14です。誤実装は機械検証で終了1になります。
