## b2cb6d8 から eadac5f4 の診断照合

状態は CHECK／標準出力への emit／既存先／未作成先の順です。

| Fixture | 初回診断 | 修復後の診断 | 状態 | stdout | named output |
| --- | --- | --- | --- | --- | --- |
| `p1217/06-no-write-control` | `P14-LOOP-PRECISION` | `USIZE-ADDITION-PRECISION` | 3/3/3/3 | 0/0/0/0 | bytes・inode・mtime 保全、未作成先と一時ファイルなし |
| `p1217/07-no-write-scalar-control` | `P14-LOOP-PRECISION` | `USIZE-ADDITION-PRECISION` | 3/3/3/3 | 0/0/0/0 | bytes・inode・mtime 保全、未作成先と一時ファイルなし |
| `c254/95-shadow-quantity` | `P14-LOOP-PRECISION` | `USIZE-ADDITION-PRECISION` | 3/3/3/3 | 0/0/0/0 | bytes・inode・mtime 保全、未作成先と一時ファイルなし |
| `p1347/N-third-call` | `P14-LOOP-PRECISION` | `USIZE-ADDITION-PRECISION` | 3/3/3/3 | 0/0/0/0 | bytes・inode・mtime 保全、未作成先と一時ファイルなし |
| `p1351/N-two-inner` | `P14-LOOP-PRECISION` | `USIZE-ADDITION-PRECISION` | 3/3/3/3 | 0/0/0/0 | bytes・inode・mtime 保全、未作成先と一時ファイルなし |
| `p1351/N-extra-wrapper` | `P14-LOOP-PRECISION` | `USIZE-ADDITION-PRECISION` | 3/3/3/3 | 0/0/0/0 | bytes・inode・mtime 保全、未作成先と一時ファイルなし |
| `p1355/N-two-inner` | `P14-LOOP-PRECISION` | `USIZE-ADDITION-PRECISION` | 3/3/3/3 | 0/0/0/0 | bytes・inode・mtime 保全、未作成先と一時ファイルなし |
| `p1355/N-extra-wrapper` | `P14-LOOP-PRECISION` | `USIZE-ADDITION-PRECISION` | 3/3/3/3 | 0/0/0/0 | bytes・inode・mtime 保全、未作成先と一時ファイルなし |
| `p1359/N-third-call` | `P14-LOOP-PRECISION` | `USIZE-ADDITION-PRECISION` | 3/3/3/3 | 0/0/0/0 | bytes・inode・mtime 保全、未作成先と一時ファイルなし |

`p1703/wrong-guard` の同一 source は両 pin で CHECK／owned／C17 が成功しました。GCC と Clang の strict C17 O0/O2 で size 512、queue 9、selected 9 を観測しました。両 pin の生成 C は同じ bytes でした。別値 guard と上限不足は修復後も CHECK 3 です。
