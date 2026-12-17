## P FIRST · #2311 — 編集前の9原本と合成の契約

固定 main `6de0b3990f18d2e09b18b88e9333f69d96ee4186`、tree `e21c291f6c88ea4b63d8c1e91036c4c2e47c50eb`。無変更の frontend-only GCC Release の `newlangc` SHA-256 は `31cc56b03911c38d2bde4252024c1ccbf03f1ea5ec3a370ed66f6b54a716bed0` です。9ソース、#2303 の ORACLE／PREDICTIONS、#2308 の oracle／FIRST のサイズと SHA-256 を各原記録に照合しました。 [ACTUAL](https://github.com/wakairo/NewLang_Compiler/issues/2311#issuecomment-7802520015) · [#2303 FIRST／oracle](https://github.com/wakairo/NewLang_Compiler/issues/2303#issuecomment-7796279472) · [#2308 原本・oracle](https://github.com/wakairo/NewLang_Evidence/tree/bdc963a66b35352ebd8ef3677f69a3fa14063104/r2308-20261217)

| 固定原本 | bytes · SHA-256 | 無変更 main の最初の結果 | 固定 oracle |
| --- | --- | --- | --- |
| #2303-01 | 643 · `1aa5e95c4868d5bf6b182961386014dd97ac24d407767918dfa3d6c2c167c136` | CHECK 0、C17 4 `V1-BACKEND-UNSUPPORTED`。owned graph は真正。entry world seal 未発行 | 旧値 (95,12) を順に渡す。商7／cell 0で既定 check・真の assume とも正常終了 |
| #2303-02 | 573 · `bc5bd788e739bf34b0008aa39f0bc895e19b7947606b4c55945c4adeadce6d58` | CHECK 0、C17 4。同じ非終端 else と entry の条件 | 結果 0,236。両モード正常終了 |
| #2303-03 | 640 · `7e2e6c8144f094df92c9b34f06da4b2fe4d0b853986762c44a3d4d08b6158896` | 実除数を指す `USIZE-DIVISION-ZERO` で CHECK／発行3 | 同じ静的拒否、出力保全 |
| #2303-04 | 237 · `3ad4ebe403ecf3a5ab4ef1f7f605f3e665ac4519e4e43e9fac9a61581c913961` | CHECK／C17 0。既定 check の strict GCC O0/O2 で診断付き SIGABRT | 既定 check の診断付き trap |
| #2308-r01 | 148 · `1b8917242927ac1cce6280e526395e781af9c17f54e82a927ade843ed8c0d486` | 3行目の read loan で CHECK 3 `LOCAL-LOAN-PROFILE` | original read の結果7を loan 外の assert で観測 |
| #2308-r02 | 206 · `0a2d547c7085bf099e11748794e5fb8ca0b6e625006d79c7e3ffec4fafe159b8` | store 後の6行目 read loan で同診断 | store の normal unit、後続 read は9 |
| #2308-r03 | 245 · `769d0d29e7915e2b2828b2236261a5c43fda6b322b923caa9b44c0ede3fee806` | replace 後の6行目 read loan で同診断 | 旧値4／後続 read 9 |
| #2308-r04 | 110 · `ac07053524bde390bcadb7f465370af02245a91302dd8afaf22029216f556573` | 3行目の read loan で同診断 | read binder への store を実 mode で拒否 |
| #2308-r05 | 126 · `e18ff34b28f86307ecfd2b1efe2bbf549becbf804bfe5b80740cea56889f9bc8` | 3行目の read loan で同診断 | loan binder の結果逃避を scope-exit で拒否 |

**元 oracle 到達 2/9。** 静的・発行拒否の stdout は0 B、名前付き出力の bytes と inode を保全。#2303-01/02 の実 owned では IF の正常辺1本、else の loop は Break 0／Continue 1／Return 0・型と結果なし。loop の通常スカラー保持契約は未発行でした。P の `read→write→read` 対照では `usize` が貸出し入口、`u8` が binder 内の `read(r)` の `P3-UNKNOWN-CALLEE` で止まりました。これにより、型条件を広げるだけでは原本に届かないことも確認できました。 [旧 #2308 FIRST RED](https://github.com/wakairo/NewLang_Compiler/issues/2308#issuecomment-7799177173) · [旧 #2303 raw](https://github.com/wakairo/NewLang_Compiler/issues/2303#issuecomment-7797486003)

- **整数貸出し・値遷移（§§13.8、17.4、18.2、19.1）。** CHECK は Available な同じ lexical place と実 mode／scope／incarnation を照合し、既存の loan と scope-exit を使う。read は current package を Copy し、store は Discardable な旧 package を捨て、replace は実旧 package を返す。同じ参照を確認する手順と発行側の型を共通化する。C17 は真正 owned の実 scope と操作、入出力を照合して順に emit する。完了済み read の binder が次の write に残らないことを `usize` と `u8` 双方の read→write→read で測る。固定 field、pointer、swap の既存専用契約と出力保全を比較する。
- **非終端辺（§§19.1、27.8）。** 同じ loop target と真正な header／Continue の closure を検査し、正常辺なしなら結果の箱・join・Return を作らず C17 の反復を発行する。IF の結果と外側状態は実正常辺だけが供給する。元の `observe` を保った別入力で `observe(quotient, 8)` に変え、時間上限付きの未終了と生成 C の明示 Continue を照合する。固定04の偽の assume は実行しない。
- **入口・退役の判断。** CHECK の `source_local_loan` と `call`、`nl_control_profile_tree`、`copy_call_loan`／Change、`nl_control_scalar_loop`／IF ARM を照合する。本体中の direct scalar read/store の存在だけを理由に共通 lowering から外す条件を退役させる。既存専用機構には実際に別の証拠が必要なものを残す。最終差分で既存入口と間接試験を確認し、gcc/clang strict O0/O2、正負、既存 CLI/OOM、rollback/no-clobber、通常・sanitizer を同じ最終版で資格化する。 [Track P メモ](https://github.com/wakairo/NewLang_Evidence/blob/9ed9700b551e1c5209766584f70f86fa11344143/TRACK_P_MEMO.md)

P の逆方向対照は `u8 f83be46ed62252d487e78b04c28fd1bc0dc07673b8adc56240eb6a7cdbb31441`、`usize 2f8a6024541bef0c071165b54c807209c729a6f9f50e0a210a8373f22b921767`。誤った観測値の有界対照は `bd2cac3446ce0f4af116273946bfe0597245d2e6f87edb9fb6fef71d1003f080` です。既存の規則・issuer と固定合格条件で閉じられない場合は該当 scope を STOP C とします。
