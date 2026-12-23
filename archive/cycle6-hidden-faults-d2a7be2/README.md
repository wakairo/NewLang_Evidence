# CI再編 #2454 の独立検証（候補 d2a7be29、2026-12-23）

- selection.md: 実行前に固定した対象（SHA-256は #2453 のコメント7987215409）。H1とH2の戻し方、S4の場所は実行後に変えた。理由は下。
- H1.patch: 空の整数区間を証明とみなす。p1699_guarded_product_native が、拒否すべき入力の受理で失敗。
- H2.patch: 終わった保存場所へのpointerを出力する。元のcommitを逆に当てると、後から入ったコードがbuildできないので、検査の結果だけを無効にした。p2316_pointer_storage_lifetime が失敗。ctest-H2.txt のほかの失敗は、1回目のbuild失敗の後に同じ出力先を使ったための FileExistsError。
- H3.patch: f034eaf7 の保護を外す。固定した形では、試験も全2,389本の .nl の判定も変わらない。actual.contradictory も常にfalseにすると、誤受理は出ず、正しい例1本（array-other-length-only）が拒否される。危険側の検出の証拠には数えない。
- S4.patch: 確保失敗の経路で1か所の解放を忘れる。最初の2か所は、26件のどれも通らない所だった（s4-first-attempts.txt）。通る所を実行範囲から選び直すと、26件すべてがASanの漏れ検出で失敗。
- covcmp.py / covcmp.txt: 26件と代表8件の実行範囲の比較。
- ctest-src.txt の p1544_native は、手元にClangのUBSanランタイムが無いための失敗（どの版でも同じ）。
- 実行した範囲: 名前に rollback、oom、named、fault を含まない1,103件。含む588件は、S4以外では流していない。
