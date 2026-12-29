# 保管先のループ運搬を含む統合の観測

固定統合 `742668898a69d4c5585dc1b0699d39205e58dd68`、tree `7351f9d7b70a9fc296e44a41ecc980b98583ef36`。直前の私有検証 `bb9ccf2499e2124af11c4cb91aff6fe138418fb7` は、追加の交差入力で見つけた既知の `Held` の運搬を修復した。統合差分は通常の直和と実payloadの検査を通った保管先を対象に、既存の同じslot・variant・payloadを保持するContinue検査へ通す。負例の責務放棄はP5、異なる実ownerを2slotで入れ替えるとP14。恒久の `holding.py` にはそれらと、元の確保・解放列が一致する正例を追加した。

型付きbyteの差分を含む最終の通常CLIはLLVM付きGCC 14.2 Debug。観測用CLIは同じsourceへ前回と同じpatchを加え、GCC 14.2 Debug frontend-onlyで構築した。Mの事前指定合法10本で本体不要7、本体あり2、拒否1。拒否対照とDeferred対照は両CLIで拒否。W06は本体を開かない試行でも完結した。 [W06の実行記録](https://github.com/wakairo/NewLang_Evidence/tree/27eafa1f7d97a8a105258e4091182e8bd9edf301/cycle25/c-heap-byte) · [観測の入力](https://github.com/wakairo/NewLang_Evidence/tree/b4482131a5d53a23d190c33b27c33ee2905297a2/cycle25_m/oracle-v2)
