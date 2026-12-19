## P REPAIR FIRST 追補 · Required の基点比較

C の Required 追記を個別 GET。初版 `033139e` の Required GCC、Clang、独立 C17 Reference は同じ失敗11件で一致しています。Early の3件に加え、残り8スイートの関連原本を基点 `2b76722` と初版で測りました。失敗行で止まる旧ドライバの後続も個別に測定しています。

| 対象 | CHECK／C17 の基点 → 初版 | 分類 |
|---|---|---|
| p1217 06・07 | 3／3 → 0／0 | 不変 Copy 積を含む scalar loop の保存枠に到達。08 と既存負例は維持。 |
| p2109 3 形・p2112 7 形 | 0／4 → 0／0 | loop 後の通常 block、IF、字句貸出へ共通 C17 が到達。複数 Change、比較順の反転、元の異なる read は各入力の仕様に従う実値を別々に資格化する。 |
| p1188 95、p1347／1351／1355／1359 計6形 | 3／3 → 3／3 | `USIZE-ADDITION-PRECISION` → `P14-LOOP-PRECISION`。更新を伴う cyclic frame の拒否に到達。拒否例の標準出力ゼロ、既存出力の内容/inode/mtime/ctime、未作成先と一時ファイルなしを確認。OOM sweep の到達と結果は修正版で確認する。 |

固定原本・旧 oracle と raw を保持し、追加受理12形は、比較の両辺、実更新先、旧値、兄弟値を strict native で照合します。案Aは Early 3件を先に独立確認済みで、追加範囲も公開前に確認します。 [C 追記](https://github.com/wakairo/NewLang_Compiler/issues/2343#issuecomment-7866140996) · [Required GCC](https://github.com/wakairo/NewLang_Compiler/actions/runs/50480096371/job/155760084201) · [Required Clang](https://github.com/wakairo/NewLang_Compiler/actions/runs/50480096371/job/155760084119) · [C17 Reference](https://github.com/wakairo/NewLang_Compiler/actions/runs/50480096368/job/155760083910)
