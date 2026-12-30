# 固定版・入力・検査器

- コンパイラ `0a4864c91a5b9d7176f55df9ffaa9de554be9e1d`、tree `d07f6bfa9ef59556487807dc7ac5a3ab8f6f06a4`。GCC 14.2、CMake 3.31.10、Release frontend-only。
- 18本と旧読取り器は第27回Fの公開固定版から復元した。Cの観測に使われた9本は同じバイト列を確認した。 [Fの原本](https://github.com/wakairo/NewLang_Evidence/tree/cf308dd5c1a816a3c616578382ced38900d14921) · [Cの観測器・原本](https://github.com/wakairo/NewLang_Evidence/tree/95ad51c3bcea6024895511eaaad66237375d7251/cycle28/c/carrier)
- `observe.py` と `observe-results.py` はCの公開読取り器そのまま。独立取得した別コピーへstderrの観測を追加した。比較は所定の出力と診断から観測行だけを控除。 `measure.py` が独立の両入口比較を取り、既存named出力のバイト列・inode・mtimeと未作成先も照合した。
- `omit-test-seal.py` のコピーは必要検査の省略を照合する試験専用。通常ビルド、正本、実際のCHECKで生成された証拠および読み取るartifactは無改変。変更の抜粋は生ログに記録した。
