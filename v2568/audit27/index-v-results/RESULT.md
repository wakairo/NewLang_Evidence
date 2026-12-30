# 索引ストアのオーナー提出4案を独立検証

同じ主表・逆引き表を持つ索引ストアで、課題Aは競合PUTのタグ移動、課題Bは既存2キーのタグ交換。各課題の候補を対応する独立のオラクル `after_a`・`after_b` に渡した。固定Evidenceは `74e2eaff3abfde01b2c9022e72e54f895a8835a5`、Compilerは `c7881021ab61c7154c15f9a3f8b850da4ad28a8e`。オーナーの8工程は完了し、返却アーカイブの通常ファイル10点と内部指紋を確認した。 [固定条件](https://github.com/wakairo/NewLang_Evidence/blob/74e2eaff3abfde01b2c9022e72e54f895a8835a5/v2568/audit27/index-store/PLAN.md)

| 対象 | C・厳格C17 O2 | Pank・厳格C17 O2 | C・ASan/UBSan | Pank・ASan/UBSan |
| --- | ---: | ---: | ---: | ---: |
| 変更前の固定基線 | 72/72 | 72/72 | 72/72 | 72/72 |
| A　競合PUTでタグ移動 | 78/78 | 78/78 | 78/78 | 78/78 |
| B　既存2キーのタグ交換 | 76/76 | 76/76 | 76/76 | 76/76 |

変更候補は2構成を合わせて616実行、基線込みで904実行。固定の10命令系列について、失敗注入なしと各単独の確保失敗地点を試した。両方向の検索応答、旧状態、出力と入力の保全、確保の順序・サイズ、解放回数が期待どおりで、最初の失敗条件は全ての系列でなし。系列別の件数を公開集計に記録した。 [全件集計](aggregate.json)

Pankの基線と両変更候補は通常CHECKとC ABI生成が成功し、生成Cの `assert` 失敗経路は0。GCC 14.2.0の `-fanalyzer` は手書きCとPankの生成Cの全6本で警告0。今回の2変更については、実装・受理・固定条件での実行のいずれにも差は観測されなかった。主表・逆引き表の整合を全入力について証明したわけではなく、複数同時故障や別のデータ構造での限界は未測定。

## 再現条件

固定Evidenceの `index-store` を `/fixed`、固定Compilerを `/compiler/newlangc` に読み取り専用で割り当てる。Compiler実行ファイルのSHA-256は `ab32d594624df938718b47aa0c70e0b37a13c70dbfb52cb3ecaad369a725879e`。返却物の維持候補の `result.source` だけを、私有の読み取り専用の `/candidates/task-{1,2}.{c,nl}` に置く。GCC 14.2.0、Python、LinuxのUAPIヘッダーが読めるネットワークなし・非rootの隔離環境で、専用の `/out` だけを書込み可能にして [検証コード](verify-in-box.py) を実行する。CLI・オラクルは固定基線の公開物を使用し、モデルのテキストはソースのデータとしてのみ渡す。私有の候補、監査本文、返却アーカイブ、生ログは公開していない。Track Vの追加モデル実行・課金APIは0件。 [固定の再現手順](https://github.com/wakairo/NewLang_Evidence/blob/74e2eaff3abfde01b2c9022e72e54f895a8835a5/v2568/audit27/index-store/VERIFY.md)
