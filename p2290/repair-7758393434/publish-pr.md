Refs #2290

## 対応範囲

Pank Minus 0.8 の ordinary 整数値保持変換を、解決済みの型、評価済みの値、到達する正常辺で CHECK と C17 が照合します。直接の算術式と不変 let／Copy は同じ発行元に結びます。正常辺が合流するときは、実際に合流へ届く値の範囲を使います。

積型 helper の `usize→u8` は、同じ値への assertion に加え、既存の field snapshot を Copy する短絡右辺で使えます。`&&` の真辺と `||` の偽辺で上限を確かめます。上限不足、別の snapshot、反対の辺、直接の再読取り・計算・ブロック式は既存の拒否を維持しました。未評価の右辺でも従来の checked Copy の資格を照合します。

早期 Return の実呼出しでは、正常辺と矛盾する実引数の具体値を範囲計算から外し、同じ字句上の値に由来する型付きリテラルと Copy の定数を保持します。到達する範囲外の値と、実引数に由来する上限未証明の Copy は拒否します。

拡幅なしの ordinary 呼出しの受理、専用 widening の別由来値の拒否、R 原本05／06 の正常合流境界、積型を含む assertion の既存対応も再確認しました。名目 byte、uintptr／アドレス、descriptor／Change と loan の資格は既存の検証を通ります。[前回の引き継ぎ](https://github.com/wakairo/NewLang_Compiler/issues/2290#issuecomment-7758192816)

## 検証

- 保護 main、公開初版、前公開版、修復版を同じ source で比較しました。保護 main が通る積型の短絡を回復し、早期 Return の再検査で拒否していた直接 `u16(1)`、不変束縛、その Copy を通しました。[初回実測](https://github.com/wakairo/NewLang_Compiler/issues/2290#issuecomment-7758607967)
- P2290 の62件を GCC と Clang ASan・UBSan で確認しました。生成 C の O0/O2 で、短絡左辺は1回、右辺の変換は到達時だけ1回、早期 Return 後の加算と変換は0回、正常継続では各1回です。
- 積型 helper の RHS 実評価・未評価、不変定数 Copy の早期 Return に割り当て失敗を注入し、CHECK のロールバック、名前付き出力の保全、再試行を確認しました。
- 最終 tree の GCC Release frontend／C17 全登録 CTest は `1,536／1,536` 合格、`564.37` 秒。固定 clang-format 23.1.3 も通過しました。

base `f96baf5c2dbcf46b3e9054b17964c3a0e2c7b0c6`、HEAD `cb87f1d81b730a5e5df71488a9f551148d524251`、tree `869866a0e1b577be7cc55d115b2fd0eb440fb705`。full-index diff は20パス、117,428 B、SHA-256 `a1690111a82d27df1a09f2f200b2f3da47ce6b253da84b19b0122b1100e5b817`。
