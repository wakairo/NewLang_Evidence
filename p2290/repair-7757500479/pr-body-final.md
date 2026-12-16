Refs #2290

## 対応範囲

Pank Minus 0.8 の ordinary 整数値保持変換について、解決済みの元型・先型、実際の値、到達する正常辺、型別の範囲を CHECK と C17 で照合します。直接の算術式と不変 let／Copy は同じ評価済み producer に結び、一度だけ評価します。複数の正常辺が合流した場合は各辺の上限と実 Return を確認し、全正常辺で値が収まる場合に変換を許します。

既存の scalar comparison と IF、後続の unit／readonly consumer では、選択済み widening の実結果と Copy の来歴を維持します。拡幅なしの普通の呼出しでは、独立した u8 実引数と複数呼出しの旧受理を維持します。無関係な通常積型の宣言がある source でも、同じ値への sequenced assertion が証明する usize→u8 変換を扱います。名目 byte、uintptr／アドレス、専用の descriptor／Change と loan の資格は既存の境界で検証します。

## 修復と確認

公開初版 8aa810cb から2コミットを早送りしました。署名だけで普通の unit 呼出しを捕捉した gate を除去し、実際の widening consumer の照合を維持しました。早期 Return を取る呼出しの具体値を正常辺へ再適用して範囲を失う事例は、発行済みの正常辺と同じ値の範囲に基づいて計算します。既存の内部 guard API 呼出しは維持し、assertion 専用の照会を追加しました。

- R の固定原本05は CHECK／C17 0、GCC・Clang strict C17 O0/O2 と UBSan で実値 65535、65000、23、29 の assertion が成功。固定原本06は CHECK 3 の NUMERIC-CONVERSION-RANGE で停止し、標準出力ゼロと名前付き出力を保全。
- P1933 は60正例と14拒否例を native O0/O2 まで検証。拡幅ありの同ビット別由来値は C17 4、拡幅なしの独立値と複数の普通の呼出しは C17 0。
- F 公開入力では、初版 CHECK 0／C17 4 と保護 main CHECK 0／C17 0 を再現。修復版は CHECK 0／C17 0、生成 C は保護 main とバイト一致し、strict native が成功。無関係な積型を含む assertion 付き source は初版 CHECK 3、保護 main と修復版は CHECK／C17 0。
- 最終 tree の GCC Release frontend／C17 は 1,536／1,536 合格、575.92秒。P2290 の Clang UBSan、固定原本の GCC・Clang strict C17 O0/O2・UBSan、既存 rollback／OOM／no-clobber、固定 formatter を確認しました。

初版の FIRST／RED／raw と R の固定原本を保持しています。新しい source family、公開 issuer、反復間の帰納はこの PR の範囲外です。

固定 base `f96baf5c2dbcf46b3e9054b17964c3a0e2c7b0c6`、HEAD `195ff9f3b7f8d8416b90be4216f29b9fc0e0430b`、tree `9e0731a4cf8cfc1b29b0cf7a8cbeafd999f1b977`。full-index diff は20パス、111,633 B、SHA-256 `820389d36342b85f92207c25aa277c239ede51f7372b5406d6ee3a5d0d1933ea`。
