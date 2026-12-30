# 第27回 Track F 後続統合の独立審査

**直接差分 3e45dffa と後続統合 69cc052f は指定範囲で採用可。** 前回保留した片腕だけがReturnする直接MATCHは、CとMが裁定した固定例および今回の両向きの対照で解消した。 [C RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8211384559) · [前回F報告](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8211370871)

| 版 | 完全SHA | tree |
| --- | --- | --- |
| 比較親 | `557e84431a1cc651b0e451183433fa53c7e5d4ed` | `cc0c3b4e005eeb038b06fd8568468a34dadd1831` |
| 直接差分 | `3e45dffa958d2db893b1f6a4554e1435d24bbeea` | `1f50753562bac78b773376bbb3839d562b670976` |
| #2647 | `69cc052fc31968c01a4bb8beadd3fb9a7aa6d9f9` | `d07f6bfa9ef59556487807dc7ac5a3ab8f6f06a4` |

統合の直接親は `7127b26a42fb1473810aa17934502fe1873c6f05` と直接差分 `3e45dffa`。第一親鎖に #2646の固定 `bc90d7298356e26e661d9466eb6b0ff45b76599b` がある。候補間の `src/`、`include/`、`tests/`、`ci/`、それぞれビルドしたバイナリのSHA-256は同一。文書・workflowの7ファイルが異なる。現行Pank Minus 0.7規範とerrataは3版で同じblobを確認した。 [版と親](identity.tsv) · [仕様blob](specification.tsv)

## 到達した判定と実行

- Mの裁定文に添付された `inline-return-one.nl` と以前のF入力は同じバイト列。親はCHECK/C17とも3/`CUSTODY-MATCH-CONTINUATION`。両候補はともに0。Full成功はpayload内の実root、実Domain、backingを一度終えて101をReturnし、OOMでEmptyの場合だけ通常結果0が続く。実trace `A1:2 F1` / `N1:2`。
- 独立の正例ではFullがReturnする時は値101・外側71、Emptyが唯一の正常腕なら値14・外側22。逆向きではEmptyがReturnする時は値11・外側41、Fullが正常なら値101・外側52。両向きとも対象の確保に成功した時だけF1。後続の書込みは直前値9を確認するため、早期Return側の値が通常腕へ混ざれば失敗する。
- Empty Return、Full内に入れ子のReturn、Fullからの通常継続を、別の実確保の成否で切り替えた。観測した値と外側状態は11/41、33/61、101/52。対象が確保できる時だけpayloadを読み、元のownerを終える。別の実ownerを値203のread loanとともに持ったまま、内側のwrite loanで関数を呼んでも、値203と最後の実解放F1を保持。各割当の失敗設定と組合せを記録した。
- 通常腕だけが除数3を書いて後段が21/3を行う対照は両候補で受理。早期Returnの腕だけが除数3を書き、唯一の正常腕がその根拠を持たない対照は、両候補の両入口で演算の `INTEGER-ARITHMETIC-PRECISION` に到達して拒否。親は先にMATCHの `CUSTODY-MATCH-CONTINUATION` に当たる。
- Fullの早期Returnで元owner全体を残す、または実Domainを終えない対照、Full内で入れ子のReturnにbackingを残す対照は `P5-SCOPE-OBLIGATION`。既存のowner・backing破棄対照も同じ責務違反。両腕通常・両腕Return・外側の独立ownerの先行対照は親と両候補で通過。
- コード上、`checked_match` は既存の認証済み入来辺で唯一の通常腕を合流し、`branch_exit_evidence` はby-valueの条件付きowner MATCHの各armに保存済みの実Returnだけを射影する。各armの値・factのprefixと実終了状態を `check_function_return_effect` に渡す。生成Cではswitchの実tagを一度選び、Emptyと入れ子のReturnが通常継続や除算を迂回することを確認した。 [全ログと生成C](results/)

実装から独立したF Cloudで3版をビルド。GCC 14.2、CMake 3.31.10、Release frontend-only。通常 `--check`、名前付き `--emit-c17-to`、strict GCC C17 O0/O2を通常とASan+UBSanで実行。採用判定で使う対照は18種で、両候補12受理・6拒否。各候補の厳格実行・sanitizerは各62/62。初回試料にあったグループ化と補助関数の束縛の不備を修正して再計測し、二つの終了漏れ負例は変更箇所を `run` の実Returnへ限定した。初回・追試・絞った負例はすべて別に保存した。全拒否で既存C17のバイト列・inode・mtimeと未作成出力を保全。3版のholdingは終了0。 [入口・先頭診断・時間・実行集計](results/matrix.tsv)

LLVM、全CTest、未指定のMATCH形、混在する多腕や任意の間接呼出しは未確認。前回の固定18組の集計は前回報告を参照。 [前回の固定統合審査](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8211370871)
