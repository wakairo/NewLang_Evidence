# Track P #2304 · ordinary CLI の契約モード

保護 main `9af43bdada4a383ad5fa2fbf8f844f91614a3e20`、tree `e89853007a9cd25586f6de2e9c5c7cbc0ce91176`。Pank Minus 0.8 §§8.1、8.4、20.4、34.1、34.7、34.12。基点 compiler は #2301 の同一 tree で確認した実行物と SHA-256 一致。`first/`、`baseline/` は固定原本と基点コマンド・raw。初回の明示 assume は CLI 2、発行 stdout 0 B、既存出力を保全。既定の偽は GCC O0/O2 の両方で診断 trap。[ACTUAL](https://github.com/wakairo/NewLang_Compiler/issues/2304#issuecomment-7796211096) · [FIRST](https://github.com/wakairo/NewLang_Compiler/issues/2304#issuecomment-7796247842)

CLI mode は証拠を発行しない。両モードとも source CHECK で `assert` の名前、Bool、純粋性、P 自体の前提を検査し、同じ実値／version と同じ owned graph を C17 が検証する。明示 assume は、その admission を通った core assertion の実行を省く。既存の下流演算はそれぞれの実 operand 上で事実を利用する。未知／矛盾 mode、別値、変更後の stale field、未検査の述語演算、字句 shadow、専用 emitter の境界を対照にした。偽の assume の native は行っていない。

固定 HEAD `ab1a1879068a69101a65a72af6caa0da5ab58c59`。案Aの production pin `35ad91426f859687f3e785a5d62c2d426c175f54` からは現行 CLI help の期待値3行だけを変更した。案Aの再確認は `review.txt` と `option-a/`。独自対照で P 専用の除算だけが消え、下流の除算、write、unit 引数の前後順序、通常関数 `assert` を確認した。固定後の変形は production 差分0で結果19と実引数順76→4を両 mode・両 compiler の strict O0/O2 で確認した。

拡大試験初回は CTest の JSON が未ビルドの実行物を command に含めず18件が起動しなかった。既存 CLI help の期待値2件も更新を要した。初回ログと、CTest 定義から target を集め直した最終正常82件のログを保持した。関連 ASan/LSan・UBSan 各11件。Debug／Release は双方の mode の生成 C が byte 一致。名前付き出力は assume の実 CLI 入口で staged flush/close/rename と282 allocation 点を照合した。全体の必須 CI は公開の自然 PR run に引き渡す。[Draft #2305](https://github.com/wakairo/NewLang_Compiler/pull/2305) · [P メモ](https://github.com/wakairo/NewLang_Evidence/blob/99b1390abaf159263a543b5cc2436daed86e282f/TRACK_P_MEMO.md)
