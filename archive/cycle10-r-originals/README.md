# 第10回の独立原本（Track R）

NewLang_Compiler [#2502](https://github.com/wakairo/NewLang_Compiler/issues/2502) で固定した31件（A 16、B 9、C 6）と、期待する結果です。固定した時刻は 2026-12-25T02:15:57Z で、その後は変えていません。

| 場所 | 内容 |
| --- | --- |
| `first/src/` | 原本 A01〜A16、B01〜B09、C01〜C06 |
| `first/expected.json` | 各件の期待（受理か拒否か、実値、規則の節番号、比べる相手）。Cは元のC関数の契約も含む |
| `first/harness/` | 測定の手順 `run.sh`、原本を作った `gen.py`、測定器の確認用 P0（成功するはず）と P1（失敗するはず） |
| `first.tar` | FIRSTに書いたSHA-256の対象そのもの |
| `MANIFEST.sha256` | ファイルごとのSHA-256 |

## 確かめ方

```sh
sha256sum first.tar MANIFEST.sha256
(cd first && sha256sum -c ../MANIFEST.sha256)
```

- `first.tar`：`d9072e0cb2bd6a8866c68f3ae35c46ecad4cd3d07e20c7d3ef9da212ccb8be08`
- `MANIFEST.sha256`：`8e755d75946d1a4b2377a1f85e7218a8323911b2de48884f9f15ce361cc2250d`

## 測り直し方

```sh
bash first/harness/run.sh /path/to/newlangc gcc-14 first /path/to/output
```

測定の結果は #2502 にあります。候補 `646175cd9d560ec45987059b42d97e59b96cf5b4` で期待と違ったのは B02、B05、C02 の3件です。
