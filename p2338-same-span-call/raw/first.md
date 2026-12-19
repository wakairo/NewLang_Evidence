## P REPAIR FIRST · 同じ span の到達辺と Copy extent

[ACTUAL](https://github.com/wakairo/NewLang_Compiler/issues/2338#issuecomment-7863341078) の固定 HEAD `56d89e2699a485b4d5df25ca605cd8812b9dbfde` で、P 自作の対照を編集前に測定しました。compiler SHA-256 `9b31fe4256ef52f66feaa7be4cab535f947bd886207ef14164f0570622b1caf6` は前 handoff の値と一致します。元 Array は `(31,54,89)`。同じ `subspan(...,1,2)` の `index < len(window)` だけで更新します。

| 対照 | 固定入力 | 旧 CHECK／C17 | 期待する実値 |
| --- | --- | --- | --- |
| 書く `index=0` | 1,172 B `7e778aa0ef530620943b161eadc1a89aaa716dc6fa7e9bde6d294a6abf6f7319` | 3／3、書込み式の P7 | `(31,72,89)` |
| 飛ばす `index=2` | 1,173 B `1ceb43b7e2c95b466683fcd8156eab1ccaca2bcce6bc4e8c7b385afd765e4c52` | 3／3、直接 call の P7 | `(31,54,89)` |
| 書く→飛ばす→書く `0,2,1` | 1,715 B `02d1e8172835db352e9a6a270ebe754b24ec61e81a92302ddd41223d9482fd3f` | 3／3、2 回目の直接 call の P7 | `(31,72,89)`→`(31,72,89)`→`(31,72,97)` |
| Copy を経た同じ添字 | 1,739 B `8bf626d3f3b510b9d15db9d50acb86df0e0f36a44ff5450bdb3fa513be23c0ab` | 3／3、2 回目の直接 call の P7 | 同じ 3 結果 |

負対照の `<=` の端と、別の範囲外添字はいずれも CHECK／C17 3／3 `SPAN-ELEMENT-BOUNDS`。旧拒否はいずれも stdout 0 B。既存出力の inode・mtime・内容と未作成出力を保全しました。

現行 CHECK は両腕を残します。実 `index=0` が到達する書込み腕は通常の単一子を検査できます。`index=2` の呼出しでは特化値と書込み腕が矛盾し、同じ span から得られる字句上の位置は `[0,1]`。現行の `write_ref` は定義時と保持する非到達腕にも単一子を要求して P7 に止まります。実際に到達する書込みの単一子と、ソース腕の有限な位置の確認を分ける必要があります。

Copy した extent の独立原本は 608 B、SHA-256 `f7dbe6db52d711022f7f3e155526e3923363df9a94335abdd4f4630b6857569a`。注入なしでは CHECK/C17 とも 0、C17 4,038 B。既存 CHECK の OOM sweep は OOM status の検査で失敗。既存 C17 fault harness では CHECK の P7 への誤分類に加え、後段で `V1-BACKEND-UNSUPPORTED` を観測しました。`same_span_length` 内の extent 照会が「根拠なし」と OOM を同じ false で返す経路が原因です。元 raw を保持しました。
