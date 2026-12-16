Refs #2290

## 今回の修復

選択済みの普通の固定フィールド書き込み貸出で、貸出対象と独立な `usize` が同じ字句 Copy として範囲証拠を保持していれば、貸出内で `u8` に変換できます。通常の関数を特定する処理から貸出の別個の資格確認を切り離し、CHECK の共通変換に評価済みの Copy を渡します。既存の範囲、借用、対象フィールド、Change、scope exit と C17 の適格性の検査を通ります。

F の公開 source は保護 main で CHECK 0／C17 0、`cb87f1d` で CHECK 3／C17 3（変換位置の `P3-UNKNOWN-CALLEE`）でした。修復版は 0／0、生成 C 1,910 B は保護 main とバイト一致です。strict native の O0/O2 では、元 field を一回置換して旧値1・現在値42・隣接値0を観測しました。[最初の比較](https://github.com/wakairo/NewLang_Compiler/issues/2290#issuecomment-7759558063)

保護 main と修復版で46個の一意な入力の CHECK／C17 結果が一致し、成功した23入力の C もバイト一致です。同じ値の Copy、貸出内 assertion、直接の replace 実引数、短絡右辺、更新前の保存済み Copy を確認しました。別の同値、更新後の field の再読取り、弱い上限、短絡の不適格な辺、未選択のブロック実引数は拒否されます。読み取り参照からの書き込みは型検査、参照の持ち出しは終了時の依存検査が拒否します。root scalar の read/write と ptr からの再貸出の実測は CHECK 0／C17 4 です。拒否時は標準出力ゼロで、既存の名前付き出力と未作成パスの不在を保全します。

## 先行する共通化の範囲

Pank Minus 0.8 の ordinary 整数値保持変換を、解決済みの型、評価済みの値、到達する正常辺で CHECK と C17 が照合します。直接の算術式と不変 let／Copy は同じ発行元に結び、正常合流では実際に届く値の範囲を使います。積型 helper では assertion と短絡右辺の既存 field snapshot を使えます。早期 Return の実呼出しでは正常辺と矛盾する実引数に由来する具体値を外し、同じ字句上の値に由来する型付きリテラルと Copy の定数を保持します。拡幅なしの ordinary 呼出し、専用 widening の別由来値の拒否、R の正常合流境界を再検証しました。名目 byte、uintptr、descriptor と Change はそれぞれ既存の資格を照合します。[前回の引き継ぎ](https://github.com/wakairo/NewLang_Compiler/issues/2290#issuecomment-7759115679)

## 修復版の検証

- GCC Release frontend／C17 の全登録 CTest は `1,536／1,536 合格、579.34 秒`。固定 clang-format 23.1.3 のプロジェクト検査も通過しました。
- P2290 の74件を再実行しました。正例の生成 C を GCC と Clang ASan／LSan・UBSan の strict O0/O2 で検証し、旧値／更新値／隣接値、短絡 RHS と早期 Return の実評価順を確認しました。
- F 原本・loan 内 Copy・短絡で実行を飛ばす形・保存済み field で CHECK と名前付き出力の割り当て失敗を走査し、rollback・no-clobber と再試行を確認しました。

base `f96baf5c2dbcf46b3e9054b17964c3a0e2c7b0c6`、HEAD `2f8d7b42f031a53c4a35e9a1e4725fa9ba98e9b4`、tree `de19e8c1ff2d528b1e4d02e301267f88f4b7f542`。旧公開 HEAD からの3パスの full-index diff は9,294 B、SHA-256 `0a5e89d8095883f47a4409656eb4425c68f35aad238505bf136bf2f168eb55d7`。base からは21パス、124,174 B、SHA-256 `8bfca3a37f841a1fae8a2036dcd61e304580260b966e2328affe96ac4fca5a15`。
