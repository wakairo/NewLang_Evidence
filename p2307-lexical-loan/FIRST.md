## P FIRST · #2307 — 普通の lexical write loan、実旧値と順序

編集前の固定基点は main `affe22b01503b7b839115e7e75caf8e99783ff94`、tree `b284c574de1bd59f342551b5867f8b91126eb3ac`。現行と凍結版の仕様 blob は `489b8ca8b421137c810cb86e22d5a0b9c15f660c` で一致。無変更の frontend-only GCC Release の compiler SHA-256 は `f4d47f17c58cb5f0639f8fdf53211d3219c3edcb135aad015fd44aa92db28589`。独立 R の公開 source と raw を原 SHA で復元し、今回の測定は別領域へ保存した。 [ACTUAL](https://github.com/wakairo/NewLang_Compiler/issues/2307#issuecomment-7799012302) · [凍結仕様 §§13.8・17.4・18.2・19.1](https://github.com/wakairo/NewLang_Compiler/blob/e634cdad8b9e307252f7b80fc28ae222804b8112/docs/reference/NewLang_v0_spec.md#L3126) · [元 R の raw](https://github.com/wakairo/NewLang_Compiler/issues/2303#issuecomment-7797486003)

| 固定 source と SHA-256 | 無変更 main の最初の結果 | 達成時の観測 |
| --- | --- | --- |
| P `ordered-usize.nl` 382 B、`a4a6fbb5b5898ef79906a594bcc62dd22c41c9914487e63e24026081532949d7` | CHECK 3／発行要求3、`loan_write(storage)` の `LOCAL-LOAN-PROFILE`、C 0 B、既存出力保全 | 初期49→7→20。左右の実旧値49、7を `select(first,second)` にこの順で一度ずつ渡し、外側の returned=7、current=20、独立 other=81。逆順と二重評価を区別する。 |
| P `single-u8.nl` 226 B、`980d93dab5164ae6c5bae79ccd59a34079b7e04d13a044e8ba2e49d1bfc31995` | CHECK 0／C17 4 `V1-BACKEND-UNSUPPORTED`、C 0 B、既存出力保全 | 同じ根拠で更新1回。body の束縛を経た旧値33と、外側 current=9。 |
| P `with-field.nl` 300 B、`1d24fddfb15e9bf6aa52bedfc37e260b0671a91e5db0e92ad8c13823aa11b02b` | CHECK 0／C17 0、既定生成1,480 B | 旧値5、current=7、sibling=12。既存 field と読取り・store の回帰を保持。 |
| 元 R 01・03、643 B／640 B、`1aa5e95c4868d5bf6b182961386014dd97ac24d407767918dfa3d6c2c167c136`／`7e2e6c8144f094df92c9b34f06da4b2fe4d0b853986762c44a3d4d08b6158896` | どちらも三指定で CHECK 3／発行要求3、同じ貸出し診断。既定 named は旧出力保全。 | 原本で最初の貸出し層を越えたか測る。01 の後段が別層で止まる場合と、03 の実除数が原因の正当な拒否を区別する。 |

反証用の負対照は、選択外の mode と実引数型、scope 外の binder、ref の直接逃避、字句上利用できない元 place、既存 conflict／旧 incarnation／依存 package の拒否。基点の `wrong-mode` と `unavailable` は CHECK 3（型不一致／未知束縛）、`escape` は CHECK 3（`P8-EXIT-DEPENDENCY`）。`wrong-type` と `ended-binder` は対象の貸出し層で先に停止したため、後段の診断を初回成功と数えない。ordinary ref 同士の併存は §13.8 の実際の競合条件で判断する。無出力、既存ファイルと inode、新規ファイルなしを発行拒否でも測る。

| 正本 | 実装と観測の責務 |
| --- | --- |
| §13.8 | CHECK が Available な直接 lexical local と現在の place／incarnation を照合し、既存の scoped ordinary write ref を発行する。固定 field の親子照合は共存する。 |
| §17.4 | 各 replace は current ref、同じ厳密型と実 read/write access、競合・依存条件を既存 Change で照合し、実旧値を返す。更新しても place と incarnation は同じ。 |
| §18.2 | CHECK の actual 順を保持し、C17 では各 actual を順に一時値へ評価してから普通の call に渡す。 |
| §19.1／§13.8 | 正常 body の結果と生き残る状態を既存の scope-exit で確認し、loan を閉じて同じ結果を外側に渡す。 |

```text
CHECK: resolve lexical place and selected scalar capability
       issue existing loan -> check body and each Change in source order
       validate result and surviving state -> close scope -> forward result
C17:   select ordinary profile from genuine owned graph, validate the world
       consume the checked root/field and scoped ref at each operation
       materialize old/new and ordered actuals -> close block -> expose tail
```

既存の `source_local_loan`、`reference_live`、Change と exit の検査を再利用する。C17 は `copy_call_loan`／`copy_call_replace`／実引数の共通 lowering を使い、型の配置・実 access・真正な証拠に基づく。旧 scalar loan の「別の field write が存在」「u8 固定」「末尾が直接 replace」という条件は必要な証明にならない。旧 read/store・固定 field を実測して適用境界を確認する。公開前はこの表と受理コードを案Aで照合し、既存 CLI/OOM を含む関連 ASan/LSan・UBSan、真正 owned、GCC/Clang strict O0/O2、両モード、rollback と出力保全を同じ最終版で確認する。新しい source／issuer、未説明の誤受理・誤生成・保全違反は STOP C。