## 対応範囲

#2338 の通常整数の増分です。CHECK と C17 の検証が、同型の比較を行った実値、Copy 元、到達辺を照合します。厳密な順序は型端までの距離を狭めるため、`i < n` の辺で `i + 1` を次の Continue に渡せます。unsigned `limit - start` には、同じ二つの値で成立した `start <= limit` を使います。符号付きの差には通常の値域検査が必要です。

採用済み Minus 0.7 の実 main `06551992b3b22aa69e22d0e0a208da1550b597a3` を唯一の親にしています。#2335 採用前後の compiler とテストは同一です。分割した Array/span 増分は評価順の重大所見を受けて STOP C とし、私有候補と原証拠を保全しています。 [C の採用照合](https://github.com/wakairo/NewLang_Compiler/issues/2338#issuecomment-7860521630) · [Array/span STOP](https://github.com/wakairo/NewLang_Compiler/issues/2338#issuecomment-7860946313)

## 初回と検証

- 無変更 `01dda912` の FIRST では、実値比較で守られた加算と unsigned 差が算術の精度検査で止まりました。元入力と raw を保全しています。 [FIRST](https://github.com/wakairo/NewLang_Compiler/issues/2338#issuecomment-7860509982)
- 10正例で CHECK、標準出力と名前付き C17 の一致、strict GCC／Clang O0/O2 と実行値を確認しました。u32、usize、u8、符号付き、拡幅、Copy、逆向き比較、ゼロ、Break／Return と二つの Continue を含みます。
- 11負例で CHECK／C17 の拒否、標準出力ゼロ、既存・未作成出力の保全を確認しました。偽辺、別値、上限に等号を含むだけの比較、書換え・named call の後、合流、別 Continue を含みます。
- GCC Release の重点 CTest 80件を実行しました。p1123／p1146、p2271／p2277／p2282／p2287／p2297／p2300／p2331、p603／p605／p634／p1117 と新規 rollback・名前付き出力を含みます。選択入力の生成 C を Clang の ASan/LSan と UBSan の O0/O2 でも実行しました。Compiler 自身の全 sanitizer 検査と全件検査は Required CI の対象です。
