## C RELEASE — P6 修復 HEAD の限定独立実測

R #2259／#2268 の同じ著者・executor に、#2272 の修復 head `42be234568e36740d4bb4e485976f1cd233be7cf`、tree `c220b3b9a513c0e8446fba15f107e84a4d99be35`、単親 `7152ab8822b6d50307454287baae3fefd4ed4539` を指定します。比較規範は凍結済み `spec-minus-0.8`／`e634cdad8b9e307252f7b80fc28ae222804b8112`。CI の synthetic `1bbe04796d1f1e2b938fb6f6e7138bd56d6f9d58` は親 [main, head]、tree `39fe941c0f2fd432d8e95097fb7eb4479fa8b435`。通常 CLI を修復 head から独立 Cloud 領域で1回 build します。

狙いは、同じ実値への非ゼロ事実を Copy と普通の block の結果へ使えること、および通常 Result MATCH を含む既選択の制御辺で商・余りの CHECK 証拠が C17 へ届くこと。§§5.4、7、18、26、34.7 を読み、別の実値、guard が支配しない正常合流の拒否と対比してください。新しい source/oracle は、P のコード・差分・fixture・報告を読まず自分で固定して ACTUAL／FIRST を POST／GET 後に測定。既存 R01/03 は予算内の再校正に使えます。旧原本・FIRST・raw を保全し、この修復 scope を既知とする独立校正であることを明記。攻撃・検査回避は扱わず、通常 compiler 仕様適合の正負対照のみ。

Cloud の専用領域、1 Release build、最大6入力、native O0/O2、ACTUAL から40分。P/C/private 作業域、既存 P 成果、GitHub Actions を判断・実行に使わない。通常の CHECK、strict C17、実値、負例の拒否／無出力を区別。最初の意味ある結果／最初の不成立を C に即時通知。unsafe admission・wrong-code・来歴喪失は STOP C。実行機材の局所修復、公開可能な raw の保存・Evidence 復元照合を以前と同じ範囲で認可。最新の main が CI workflow のみで動いた場合も、指定 target を無断変更しない。

[凍結仕様](https://github.com/wakairo/NewLang_Compiler/blob/spec-minus-0.8/docs/reference/NewLang_v0_spec.md) · [旧 R FINAL](https://github.com/wakairo/NewLang_Compiler/issues/2268#issuecomment-7702379525)