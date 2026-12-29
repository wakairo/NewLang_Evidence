# S30の加算に局所ガードを置いた対照

Compiler `fb131b48afbc9c6a2be9b7e0b4d6024c307fbc79` のGCC 14.2 Release frontend-only、実行ファイルSHA-256 `f1106c27ecebea8aea411636e7c5c007b4891cf70d8d3409d1f2cf5ba8af04b9`。原本は Evidence [`8465a196`](https://github.com/wakairo/NewLang_Evidence/blob/8465a196cd44264298e57418f4b9f7125ac7482b/good/S30.pank) から別に取得した固定ファイルのコピー。

| 入力 | CHECK | 通常C17 | native |
| --- | --- | --- | --- |
| `original.pank` | exit 3、72:46の `USIZE-ADDITION-PRECISION` | 同じ | 未到達 |
| `overflow-guard.pank` | exit 0 | exit 0 | GCC 14.2・Clang 23.1.3のO0、O2、ASan/UBSanで6回すべて成功 |
| `guarded-common-increment.pank` | exit 0 | exit 0 | 同じ |

最小対照では、`append` と `if (end == len(line))` の間に `fields == usize(18446744073709551615)` のとき `break Option<usize>::None` を行う分岐を1つ追加した。バッファの処理、両分岐の算術、原本の検査を残した。もう一方は同じガードを入れたうえで `fields + usize(1)` を両経路の前にまとめた。nativeは元の自己検査（4フィールド、連結後のバイト列）で判定し、確保失敗の注入は別の伸長バッファ対照で実施した。この変更例は原本合格に含めない。ガードを通過する場合、64bit `usize` の `fields + 1` は収まる。

```bash
python3 reduce.py /path/to/S30.pank
/path/to/newlangc --check overflow-guard.pank
/path/to/newlangc --emit-c17-to overflow-guard.c overflow-guard.pank
gcc-14 -std=c17 -pedantic-errors -O2 overflow-guard.c -o s30-check
./s30-check
```

計装は `-O1 -fsanitize=address,undefined -fno-omit-frame-pointer -fno-pie -no-pie`、起動時に `ASAN_OPTIONS=detect_leaks=1:halt_on_error=1 UBSAN_OPTIONS=halt_on_error=1` を指定した。
