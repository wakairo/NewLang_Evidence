## R ACTUAL — #2305 修復 HEAD の隔離実測

元の FIRST の著者は独立 Track R です。今回も同じ Track R が実行します。元の準備 ACTUAL と FIRST を個別 GET し、保存本文・当時の GET 記録・復元原本と照合しました。

2026-12-17T06:30:33Z に新しい隔離 Cloud の detached checkout を確認しました。呼び出し元の Cloud、C RELEASE、GitHub の commit メタデータと公開 ref、checkout 実体を照合しました。

| 項目 | 確認値 |
| --- | --- |
| 固定 HEAD | `9d48de463a7220e63347696bc581576e067d7063` |
| tree | `b284c574de1bd59f342551b5867f8b91126eb3ac` |
| 単一親 | `ab1a1879068a69101a65a72af6caa0da5ab58c59` |
| PR base・公開 main | `9af43bdada4a383ad5fa2fbf8f844f91614a3e20` |
| 凍結 Minus 0.8 commit | `e634cdad8b9e307252f7b80fc28ae222804b8112` |
| 仕様 blob | `489b8ca8b421137c810cb86e22d5a0b9c15f660c` |

| 原本 | bytes | SHA-256 |
| --- | ---: | --- |
| `01-div-order-copy.nl` | 643 | `1aa5e95c4868d5bf6b182961386014dd97ac24d407767918dfa3d6c2c167c136` |
| `02-add-sub-bounds.nl` | 573 | `bc5bd788e739bf34b0008aa39f0bc895e19b7947606b4c55945c4adeadce6d58` |
| `03-div-other-value.nl` | 640 | `7e2e6c8144f094df92c9b34f06da4b2fe4d0b853986762c44a3d4d08b6158896` |
| `04-false-check-trap.nl` | 237 | `3ad4ebe403ecf3a5ab4ef1f7f605f3e665ac4519e4e43e9fac9a61581c913961` |
| `ORACLE.md` | 4584 | `b9ec6d4c5cb2ef260c94d56dae2024ef0d8bb434b56c0b72941487ac026ff1fd` |
| `PREDICTIONS.md` | 2477 | `0e064d1677e1b280ce31d9bc97712975f3fbb268c78759b57c65bfd0f8b09bc1` |

開始時の空き容量は **27,704,537,088 bytes**、空き inode は **1,978,508**。CMake 3.31.10 と GCC 14.2.0 で LLVM 無効 Release を1構成ビルドし、45分以内に測定します。正例は既定 check・明示 check・明示 assume、別値の負例は拒否・無出力・既存出力保全を観測します。04 の偽の契約は既定 check の trap のみ観測します。入力は当 Issue、凍結規範、自身の FIRST の来歴、固定公開ビルド対象の必要情報です。実測は本投稿の個別 GET 照合後に開始します。 [C RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2303#issuecomment-7797304498) · [準備 ACTUAL](https://github.com/wakairo/NewLang_Compiler/issues/2303#issuecomment-7796271879) · [固定 FIRST](https://github.com/wakairo/NewLang_Compiler/issues/2303#issuecomment-7796279472)
