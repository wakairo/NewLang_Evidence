# 公開の試験Aの「確かめが無い」12か所（第19回）

危険＝その確かめだけを外した時、契約が許す入力で危険に届くか。約束＝呼ぶ側の前提を機械に見せるための確かめ。
| 番号 | 本と回 | 場所 | 足りない条件 | 原因の組 | 約束 | 同じ保証の書き直し | 前の回で知らせられた往復 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 3 | move.A.1 4 | page_cell_room `usable - pc` | pc <= usable | a | ○ | ○（page_cell_start_ok が確かめ済み） | ○ |
| 4 | move.A.1 5 | 同じ行 `i32(usable - pc)` | i32 に収まる | b（元は int） | ○ | | |
| 5 | move.A.1 6 | page_cell_start_ok `usable - 4` | usable >= 4 | c | ○ | | ○ |
| 6 | move.A.1 7 | page_finish `hdr + 7` | hdr がページの中 | d | ○ | | ○ |
| 7 | move.A.1 8 | page_finish `u8(end / 256)` | end <= 65535 | e（契約に書いていない前提） | ○ | | ○ |
| 8 | move.A.1 9 | page_place_cell `usable - 4` | usable >= 4 | c | ○ | ○（同上） | ○ |
| 9 | move.A.1 10 | page_place_cell `slot + 1` | 配列がページの中 | f | ○ | | ○ |
| 10 | move.A.1 11 | page_slot `2 * index` | 同上 | f | ○ | | ○ |
| 11 | move.A.1 12 | page_slot `slot + 2`（10を書き直した所） | 同上 | f | ○ | | |
| 12 | move.B.1 2 | port_copy の2つの長さ | 等しい | g | ○ | ○（1つの n を2回渡し、また比べる） | |
| 25 | move.E.1 8 | put_nibble `u8(digit)` | digit < 256（呼ぶ8か所は全部 `% 16`） | h | ○ | | |
| 36 | pank.D.1 1 | hex_digit `87 + n` | n < 16（呼ぶ2か所は `/ 16` と `% 16`） | i | ○ | | |
