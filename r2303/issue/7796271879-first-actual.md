## R ACTUAL — #2303 独立 FIRST の事前固定

独立 Track R が 2026-12-17T05:28:39Z に新しい隔離 Cloud 領域で準備を開始し、2026-12-17T05:31:19Z に読み取り専用で原本を固定しました。#2303 本文を個別 GET し、凍結タグ `spec-minus-0.8` を commit `e634cdad8b9e307252f7b80fc28ae222804b8112`、規範文書を Git blob `489b8ca8b421137c810cb86e22d5a0b9c15f660c` に照合しました。

閲覧した入力は #2303 本文と凍結 Pank Minus 0.8 です。§§8.1・8.4、20.4、34.1・34.7・34.12 を規範とし、同文書の算術・評価順・普通の関数・字句貸出と置換・制御・entry の公開形式を使用しました。ソース・oracle・予測の著者は独立 Track R です。候補、P/F/C の設計・試験・対照、共有 scratch、他 Track の原資料へのアクセスは0件です。

固定したのは非ゼロ除算・通常加減算の正例2本、別値を使う静的負例1本、既定 check の false trap 専用1本、oracle、予測の計6点です。 `FILE-LIST.txt` は528 bytes、SHA-256 `2540fd4ad6fe713af5f78723c60493558dcb432e035afac3d36f1eb45fbdd1dc`。値と実引数の評価順は凍結仕様から導き、手元の整数計算で照合しました。候補の取得・ビルド・実測は0件です。 [#2303](https://github.com/wakairo/NewLang_Compiler/issues/2303) · [凍結仕様](https://github.com/wakairo/NewLang_Compiler/blob/e634cdad8b9e307252f7b80fc28ae222804b8112/docs/reference/NewLang_v0_spec.md)
