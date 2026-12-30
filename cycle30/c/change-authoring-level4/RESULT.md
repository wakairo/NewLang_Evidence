# 第30回 変更作成比較のレベル4

固定計画から返却されたC17/Pank各1件の編集を、資料の指紋・各ペイロードSHAを照合して適用した。素材のアーカイブを作ったオーナーの2件は完了、記録の費用は合計 $0.03260725。Cはstrict C17・ASan＋UBSan・GCC -fanalyzer（警告0）、Pankは通常CHECKとC17生成を経てstrict C17・ASan＋UBSanに進んだ。

| 言語 | strict C17の照合 | ASan＋UBSanの照合 |
| --- | ---: | ---: |
| C | 756/756 | 756/756 |
| Pank | 756/756 | 756/756 |

78系列、各756の入力／確保故障組合せにおいて、外部の応答、確保・解放、比較指紋は両言語と両構成で一致した。レベル4では両者とも満点。上端の未観測に対応する事前規則を適用し、次はレベル5をPank、Cの順に各1回測る。 [Cの観測](c.json) · [Pankの観測](pank.json) · [返却と費用の記録](receipt.json) · [固定計画](https://github.com/wakairo/NewLang_Evidence/blob/11ac3a95fd8a5320096bd09f02f856a9d6133dae/v2568/audit30/change-authoring/PLAN.md)
