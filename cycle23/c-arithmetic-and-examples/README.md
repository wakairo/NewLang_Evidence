# 第23回 C · 算術の診断と公開仕様例

基線は Compiler `ec0fd296e54facaf55a935917cab30123d6b3306`、tree `74ed0e308031ed0bd89fd5878dd88596ce5eb7bf`。診断と規範例の局所候補は `b2bc23ba34e6c8f4a70c4dec7701251c5960b7d6`、tree `d6bb9235efb0529453b1f7d84694f0dedc1d8091`。後続の統合 PR #2629 は別のSHAです。

GCC 14 Release frontend-only。規範例は固定候補の `docs/reference/NewLang_v0_spec.md` から試験が取得します。Counter、Text、借りた直和の3本は主関数もそのまま使います。別掲のgrowは前の例のTextと関数を使い、1要素を格納して2要素へ拡張する主関数で、元の要素と追加要素を確認します。4本すべてCHECK、通常C17、厳格GCC O0/O2実行まで合格。診断と障害時の出力保全を含む対象のCTestは21/21。最初の局所試行で指定targetの一部を未組立だった記録も保持します。

S30原本は両版のCHECK、通常C17で同じ行72の `USIZE-ADDITION-PRECISION`（exit 3）。名前付き出力は保持されます。診断候補は `assert(fields <= usize(18446744073709551614));` を係る演算の経路で調べる案内として追加します。最大値のときだけループを抜けてNoneを返す対照は両版のCHECK、C17、厳格GCC O0/O2に成功し、候補のASan/UBSanも成功しました。対照の成功は原本の適合には数えません。

原本は [Evidenceの公開版](https://github.com/wakairo/NewLang_Evidence/blob/8465a196cd44264298e57418f4b9f7125ac7482b/good/S30.pank) と同じです。ガード付き対照は [Mの公開版](https://github.com/wakairo/NewLang_Evidence/tree/54b7e550e8c3572c1a9ba1d9ed3e6d135ebd02b4/cycle23_contracts) から採りました。各出力は raw の status と対応します。

再実行は固定したCompilerを作り、`ctest --test-dir build -R 'p2557_published_examples|p2584|p2362|p2331|p2338' --output-on-failure`。出力予定のCファイルは事前に任意の内容で作成し、`newlangc --emit-c17-to output.c S30.pank` の拒否後に変化が無いことを確認します。
