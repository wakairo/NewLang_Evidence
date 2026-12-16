Refs #2290

## 公開 source-fragment CHECK

呼出側で関数を登録しない公開 source-fragment API で、同じ字句 Copy の assertion や短絡辺から得た値域を使い、独立した `usize` を `u8` に変換する既存の経路を復元しました。F の固定例では保護 main が parse 0／CHECK 0、旧 `2f8d7b4` は parse 0／CHECK 1（`P3-UNKNOWN-CALLEE`）でした。修復版は parse 0／CHECK 0 で、owned artifact に既知の `u8(42)` が残ります。[初回実測](https://github.com/wakairo/NewLang_Compiler/issues/2290#issuecomment-7760102279)

同じ範囲照会を、独立 fragment、既存の式と束縛の内部、通常の登録済み本体と貸出で使います。公開 CHECK 入口と既存の function-block の計49対照で保護 main と受理・拒否が一致し、旧版で失われた21行を回復しました。上限不足、別由来の同値、短絡の不適格な辺、別 CHECK への根拠の持ち越しは拒否します。独立 fragment と貸出内では checked lexical Copy を要求し、他の operand の資格、専用 consumer、byte／uintptr と C17 の既存境界を保持しました。

## 先行修復との整合

固定フィールド書き込み貸出の元 field、旧値、現在値、隣接値と Change の検査を保ちました。先行する assertion・短絡・早期 Return・合流・拡幅の対照を含め、CLI では61行の実測結果と35件の生成 C が旧公開版と一致しました。root scalar の read/write と ptr からの再貸出の実測境界は CHECK 0／C17 4 です。[先行修復の HANDOFF](https://github.com/wakairo/NewLang_Compiler/issues/2290#issuecomment-7759902124)

## 最終検証

- GCC Release frontend／C17 の全登録 CTest `1,537／1,537 合格、586.92 秒`。固定 clang-format 23.1.3 に合格。
- Clang ASan／LSan・UBSan で計装した compiler の P5 unit 7件に合格。新規回帰で semantic failure、占有済み owner slot、33箇所の OOM rollback と context 再利用を確認。
- P2290 の74件は生成 C の Clang ASan／LSan・UBSan strict O0/O2 でも通過。先行する native の旧値・更新値・隣接値、短絡と早期 Return、拒否時の出力保全を再確認。

base `f96baf5c2dbcf46b3e9054b17964c3a0e2c7b0c6`、HEAD `1ef69eb8121d84598259ac2558100bd60c1b3b8b`、tree `0566e1e824cad698e0bf92550073d7852a51235c`。旧公開 HEAD からは3パス、8,964 B、full-index diff SHA-256 `9dca0ff4854f9b601cfa3c68dc9a233b218d417927c6cd9dc19db02a26e34d5e`。実 base からは22パス、129,177 B、SHA-256 `9ed3e96fc5be424eb974f19de274fa2f681127506d95f04ae20b370837edcfaa`。
