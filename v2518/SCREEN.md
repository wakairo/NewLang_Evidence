# 題材の選び方の記録

`ORDER.txt` の順に見て、`PLAN.md` 5節の決まりだけで取るか飛ばすかを決めた（2026-12-25）。飛ばした理由の番号は、その節の番号。

**結果：メモリと後始末12件、結果だけ4件。** どちらも目標の数。期限を広げる必要はなかった。95番で12件に届いたので、96〜99番は見ていない。
16件とも、組み立てたうえで、**既存のテストは両方の版で通り、上流の回帰テストは直す前だけ落ちる**ことを確かめた（`bench/sandbox.py self`）。

**途中で変えたもの（どちらも、実際に確かめる段で外した）：**

- **21（fontconfig、未初期化の読み）：** 最初は取った。上流が足したのは組み立ての設定を調べる小さなプログラムだけで、誤りの版を落とす回帰テストが無かった。理由5。
- **45（libxml2、xmlcatalog の長い命令）：** 最初は取った。落ちるのは470文字の異常に長い入力だけで、同じ形が別の道具で脆弱性として扱われているため外した。理由3。脆弱性の題材は使わない決まりにも合わせた。
- 代わりに、くじの続きの94と95が入った。

**選んだ人の偏り：** 1人（Claude）が選んだ。理由4（1つの関数に収まらない）で15件を外したので、**関数をまたぐ誤りはこの題材に入っていない。** 移した時の成績は、実際より良い側に寄る。

| 順 | プロジェクト | 修正 | 件名 | 判定 |
| --- | --- | --- | --- | --- |
| 1 | libgsf | `512d72c853da` | xml: various fixes | 理由4：複数の関数を直している |
| 2 | patch | `e4add5e5e093` | Fix safe_xstat error return value | **取る（結果）** |
| 3 | fontconfig | `11c7b6d89513` | Do not dereference a NULL glob string | **取る（メモリ）** |
| 4 | elfutils | `9d473aff2f7a` | libdwfl: Handle kernel module sections absent from sysfs | **取る（結果）** |
| 5 | elfutils | `8b1921607772` | libelf: fix OOB read in elf_getarsym 32-bit archive index count | **取る（メモリ）** |
| 6 | gzip | `20c47ed96ebb` | gzip: update output file more atomically | 理由4：大きな作り替え |
| 7 | libgsf | `6c7ea9e1c089` | OLE2: fix reading empty streams. | **取る（結果）** |
| 8 | nftables | `1de3568ef07f` | segtree: basic support for binary operations in concatenated set ranges | 理由5：カーネルが要る。関数もまたぐ |
| 9 | fontconfig | `f39e14597b70` | Fix integer overflow in FcSpacingClassify with huge advances | 理由3：壊れたフォント |
| 10 | pango | `6cc4e8116eb7` | win32: fix font matching and caching failures | 理由5：Windows用 |
| 11 | elfutils | `fc4ed7c033e3` | libdw: Check opcode table nforms before advancing readp | 理由3：壊れたデバッグ情報 |
| 12 | elfutils | `a176ef719ac6` | libdw: guard missing .debug_info in package index and CU addr lookup | 理由4：2つのファイルの別の関数 |
| 13 | sed | `1e096959acb8` | sed: fix \[cdox] at end of input | 理由4：複数の関数 |
| 14 | gawk | `9990b7bae7a0` | Debugger memory fixes. | 理由4：複数の関数 |
| 15 | diffutils | `5fe826a655ef` | diff: don't close a directory on stdin | **取る（メモリ）** |
| 16 | fontconfig | `886a6134e2d9` | Precompute comparison plan in FcCompareData | 理由1：速さの改善 |
| 17 | libxml2 | `c43dc98d27ac` | regexp: Fix issues with character ranges and escapes | 理由4：複数の関数 |
| 18 | mdadm | `a866a31b180e` | mapfile: fix relative devname resolution in resolve_md_path | 理由5：rootとRAIDが要る |
| 19 | gawk | `9ba3e3ba967a` | Fix indirect calls of sub/match/split/patsplit for bad regexes. | 理由4：複数の関数 |
| 20 | fontconfig | `156da0a4b0b5` | Add -Dfreetype build option to build without FreeType | 理由1：機能の追加 |
| 21 | fontconfig | `815e3f215b50` | Fix uninitialized read from GNU stderror_r variant | 理由5：下の注 |
| 22 | libxml2 | `d67a71d9dede` | Handle whitespace for date/time/duration types | 理由4：複数の関数 |
| 23 | fontconfig | `95e53f5229ae` | Fix race during FcConfig initialization | 理由4：スレッドの競争、複数の関数 |
| 24 | elfutils | `9a6307a56b2b` | libelf: Fix elf_update section gap fill around section headers | 理由4：複数の関数 |
| 25 | gawk | `d35c9e71fdea` | More z/OS test fixes. | 理由5：z/OS用 |
| 26 | gawk | `b270cbf3d3f9` | Bug fix for RS = "", FS = &lt;c> where c is multibyte. | **取る（結果）** |
| 27 | nftables | `9aa042b478ed` | segtree: postpone bitmask to symbol conversion for interval sets | 理由8（結果だけは4件に届いている） |
| 28 | kmod | `f0c821f77653` | Fix some trivial coding style issues | 理由1：書き方の整え |
| 29 | fontconfig | `4ba7952e0aa0` | Fix arbitrary free in cache validation | 理由3：壊れたキャッシュ |
| 30 | diffutils | `b936e4123bf2` | diff: don't leak fds with --from-file=DIR, --to-file=DIR | **取る（メモリ）** |
| 31 | libgsf | `c5e328c47a82` | xml: various fixes | 理由4：複数の関数 |
| 32 | gawk | `7f132f3b9699` | Fix issues when assigning a numeric value to $0. | 理由8（結果だけは4件に届いている） |
| 33 | fontconfig | `c66e4eeb6a9d` | Validate the contents of legacy .uuid files | 理由3：壊れた .uuid |
| 34 | nettle | `eed314bb4259` | Add a side-channel test for ECDH, ecc_point_mul with a secret scalar. | 理由1：試験の追加 |
| 35 | kmod | `9addb7dc43fa` | libkmod: Fix missing module normalization from kernel cmdline | 理由8（結果だけは4件に届いている） |
| 36 | nftables | `6a9a0bcf44bb` | mergesort: use lhs expression when sorting concatenation | 理由8（結果だけは4件に届いている） |
| 37 | nftables | `6b3d177f0097` | evaluate: set key byteorder when evaluating mapping | 理由8（結果だけは4件に届いている） |
| 38 | fontconfig | `e17806afda81` | Fix another font matching issue | 理由8（結果だけは4件に届いている） |
| 39 | fontconfig | `f478a15206a2` | Do not strip a current directory prefix off an absolute glob | 理由8（結果だけは4件に届いている） |
| 40 | mdadm | `bc327b1c8009` | mdadm: Set appropriate bitmap state during grow | 理由8（結果だけは4件に届いている） |
| 41 | kmod | `64a570298e9c` | libkmod: Separate the pre and post lists in softdep_to_char() | 理由8（結果だけは4件に届いている） |
| 42 | elfutils | `656c58e18d66` | unstrip: reject SYMTAB sh_entsize that is not the symbol size | 理由3：壊れたELF |
| 43 | gawk | `57c5e98839ea` | Small bug fix in do_strftime. | **取る（メモリ）** |
| 44 | pango | `7de234428b43` | Fix out-of-bounds access in break attribute handlers | 理由4：4つの関数 |
| 45 | libxml2 | `c2e233fc1b34` | xmlcatalog: overflow check for large --shell commands | 理由3：下の注 |
| 46 | gzip | `139bcd194b64` | gzip: fix lzw reinitialization | 理由8（結果だけは4件に届いている） |
| 47 | pixman | `9381f360583f` | rvv: Add a8b8g8r8 nearest affine fetch | 理由1：機能の追加 |
| 48 | kmod | `0c01a453199e` | libkmod: Merge all matching softdep and weakdep config stanzas | 理由8（結果だけは4件に届いている） |
| 49 | patch | `82f3911cb9e2` | Fix infinite loop when normal-format command is followed by "." | 理由8（結果だけは4件に届いている） |
| 50 | gawk | `e3f714e88937` | Fix use of unary plus with a constant in a case statement. | 理由8（結果だけは4件に届いている） |
| 51 | gawk | `f33e1eeb816a` | Fix lint messages for extension functions. | 理由8（結果だけは4件に届いている） |
| 52 | fontconfig | `4471940fabe6` | Add a hash table for fonts to generate expected genericfamily | 理由1：機能の追加 |
| 53 | gawk | `7a919c756778` | Fix a bug in CSV parsing. | 理由8（結果だけは4件に届いている） |
| 54 | fontconfig | `de1216c8d74c` | Canonicalize serialized values in FcValueListEqual | **取る（メモリ）** |
| 55 | libxml2 | `13d285727e8a` | regexp: Fix complemented Unicode categories handling inside character classes | 理由8（結果だけは4件に届いている） |
| 56 | sed | `da5cecf5532e` | sed: 'l' and printable multibyte characters | 理由8（結果だけは4件に届いている） |
| 57 | gzip | `f343ffc139a3` | gzip: don’t assume sliding window is linear | 理由8（結果だけは4件に届いている） |
| 58 | wget | `f76978a51ba9` | Regression: Fix buffer overflow in html_quote_string() | **取る（メモリ）** |
| 59 | libxml2 | `698b4186a077` | regexp: Fix complemented Unicode categories handling inside character classes | 理由8（結果だけは4件に届いている） |
| 60 | cgit | `156e859aad4c` | ui-shared: fix the Expires header on error pages | 理由8（結果だけは4件に届いている） |
| 61 | nettle | `e12e8c2820aa` | Fix bug in ocb_aes128_decrypt_message. | **取る（メモリ）** |
| 62 | fontconfig | `02d4b15daaa7` | Validate unserializable types and value bounds in FcCacheOffsetsValid | 理由3：壊れたキャッシュ |
| 63 | cairo | `2dc173f046b5` | scaled-font: Cover subpixel positions on image and Xlib surfaces | 理由8（結果だけは4件に届いている） |
| 64 | diffutils | `99e0ab04b5b7` | cmp: fix exit status with -l | 理由8（結果だけは4件に届いている） |
| 65 | elfutils | `439b12c75b37` | libdwfl_stacktrace: fix races in ELF tracker cache | 理由4：スレッドの競争 |
| 66 | nftables | `49e418238ece` | datatype: accept a numeric cgroupsv2 id on input | 理由8（結果だけは4件に届いている） |
| 67 | elfutils | `744f4ecfbd33` | libdw, readelf: validate .debug_line header_length bounds | 理由3：壊れたデバッグ情報 |
| 68 | elfutils | `0e8b57aa36d8` | elfcompress: Handle existing output files (symlinks) | 理由8（結果だけは4件に届いている） |
| 69 | elfutils | `412ff442b9aa` | unstrip: apply v2 cleanups to commit 364419bc | 理由8（結果だけは4件に届いている） |
| 70 | gawk | `8c5bd9e1f117` | Bug fix for posix mode with inf/nan. | 理由8（結果だけは4件に届いている） |
| 71 | nftables | `e458a9f752dc` | netlink_linearize: size nat register allocation by address expression | 理由8（結果だけは4件に届いている） |
| 72 | gawk | `16fba7aa5f75` | Fix eval.c:fmt_ok. | 理由8（結果だけは4件に届いている） |
| 73 | libxml2 | `c63248941708` | catalog: Fix NULL deref for nextCatalog without 'catalog' attribute | 理由3：壊れたカタログ |
| 74 | diffutils | `05fd2fe8313d` | diff: don't close stdin after comparing it | 理由7：15と同じ型（標準入力を閉じる） |
| 75 | cairo | `41e037e368cd` | font: Release temporary font options after glyph replay and subsetting | 理由4：複数の関数 |
| 76 | kmod | `6eb53e6253e6` | libkmod: Fix softdep and weakdep with two separators after the name | 理由8（結果だけは4件に届いている） |
| 77 | gawk | `6f972b907cb0` | Fix possible infinite loop in gsub. | 理由8（結果だけは4件に届いている） |
| 78 | gawk | `6d85093bb58f` | Additional fix for indirect calls of builtins. | 理由8（結果だけは4件に届いている） |
| 79 | fontconfig | `3d8734b57f55` | [Fontations] Handle id and count for OpenType in FcFontationsQueryAll | 理由8（結果だけは4件に届いている） |
| 80 | elfutils | `0da4912c6389` | readelf: NUL-terminate note owner names in handle_notes_data | 理由3：壊れたELF |
| 81 | fontconfig | `9fc06d704880` | Fix FcNameUnparse regression. | 理由8（結果だけは4件に届いている） |
| 82 | pango | `7e73702f826e` | Fix buffer overflow in pango_analysis_collect_features | **取る（メモリ）** |
| 83 | elfutils | `364419bc1649` | unstrip: reject symbol tables whose sh_size is below sh_entsize | 理由3：壊れたELF |
| 84 | gawk | `9372c1a29f24` | Fix issue with --lint and unset array elements in index(). | 理由8（結果だけは4件に届いている） |
| 85 | gawk | `0450d7a2a712` | Bug fix in printf.c:add_thousands. | 理由8（結果だけは4件に届いている） |
| 86 | elfutils | `529732848dce` | readelf: fix locendp computation in DebugFission location list parsing | 理由3：壊れたデバッグ情報 |
| 87 | fontconfig | `65e92947dc22` | Fix FcCacheTimeValid ignoring SOURCE_DATE_EPOCH | 理由8（結果だけは4件に届いている） |
| 88 | libgsf | `5825a95465c4` | Various fixes and test improvements. | 理由4：複数のファイル |
| 89 | fontconfig | `3ffaf8774c5b` | fc-cache: do not generate cache when target directory is in deny list | 理由8（結果だけは4件に届いている） |
| 90 | cairo | `f32e8d262fa0` | fix gap between abutting rectangles under ANTIALIAS_NONE | 理由8（結果だけは4件に届いている） |
| 91 | gzip | `4c5599f1fea0` | gzip: fix two stale-state LZH decoder issues | 理由8（結果だけは4件に届いている） |
| 92 | gawk | `5d7b6a623f18` | Bug fix for x^LONG_MIN and add test. | 理由8（結果だけは4件に届いている） |
| 93 | nftables | `e052d61a144f` | parser_json: initialize geneve options list for empty tunnel array | **取る（メモリ）** |
| 94 | gawk | `e062a11d4d5b` | Fix elem_new_to_scalar. | **取る（メモリ）** |
| 95 | fontconfig | `997f01f4d090` | Don't use the family table for non-string test values | **取る（メモリ）** |
| 96 | kmod | `320ca8cd1c47` | Change my email address | 見ていない |
| 97 | kmod | `7e46311d4d5d` | libkmod: honor install commands on modules with softdeps | 見ていない |
| 98 | diffutils | `a9690df27a69` | diff: fix --to-file=dir and --from-file=dir with multiple files | 見ていない |
| 99 | elfutils | `f15c63eb325d` | libdw,readelf: fully support DWARF5 supplementary files and forms | 見ていない |

飛ばした理由の数：理由1 6件、理由3 12件、理由4 15件、理由5 5件、理由7 1件、理由8 40件。
