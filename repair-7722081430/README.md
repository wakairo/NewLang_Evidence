# P #2271 Required CI 修復証拠

C RELEASE 7722081430 と追補 7722106742 に従った実測です。
`first` は b2cb6d8 の固定入力・出力、`ci-b2cb6d84` は同じ旧HEADの
Required失敗7 jobの GitHub から取得した原ログです。
`qualified` は修復HEADの実測です。旧 p1703 入力と旧期待は
first/cli/p1703/wrong-guard と first/p1703-original-run.py にあります。
manifest は UTF-8 の対象ファイル全件と SHA-256 を保持します。
生成テスト実行ファイルは再生成できるため、この保全には含めません。
