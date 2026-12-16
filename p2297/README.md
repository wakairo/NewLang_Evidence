# Track P · #2297

Pank Minus 0.8 §§27.5–27.9、27.11、34.7–34.9。固定 main c6ff814902310d1c22f786c1105f7122059e8738、tree 0566e1e824cad698e0bf92550073d7852a51235c。

- ACTUAL と編集前 FIRST は Issue #2297 の 7764637362 と 7764691646。ベースの CLI 実ファイル SHA-256 は 9b83a3f6f877e39e02f33cd84f8761b3273cdf90fec0f0ee32dc9516fd405517。cases、first-sha256、comparisons/base、raw-fragment が元入力と実測。比較対象の別トラックの原資料はこのコホートに含めていない。
- 最初の私有版 31c4c33bbe6341a23aa13b767176ef69315b3014 の短い native 対照と初回全件試験中の結果を保全した。初回の全件試験開始では、既存 p1738 harness が PATH 上に Clang を見つけられなかった。Clang を追加した再開時には既存 p1227 の出力先が残っていた。
- 初版の6既存スイートで拒否位置が減算等とは独立な専用ループの usize 加算から後段の closure へ移動した。基点・初版・修復版の固定比較は regression-cases と comparisons にある。修復版は、同一反復の usize 範囲を使う際に、表現可能な CHECK の entry frame を要求する。
- 確定版 691d3aef5499105be6ec0ce2729a87947b83a894、tree f0ebcd34aa1fe5da050a18db01867393955c8db3。範囲は単一 active loop の単一 usize carry。初期値の下限を使った減算に対し、到達する同一 loop の各 Continue の実引数で帰納条件を充足する。到達性・順序付き引数と範囲証拠を区別し、C17 は同じ header を再検査する。
- 修復版の GCC／Clang strict C17 O0/O2、native の実値と評価回数は repair-native-*。公開 source-fragment 対照、負例の無出力、名前付き出力の保全、rollback を含む。最終 tree の CTest inventory、全件ログ、sanitizer ログと公開 pin／CI は独立したファイルで確認できる。

Issue https://github.com/wakairo/NewLang_Compiler/issues/2297
