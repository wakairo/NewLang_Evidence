# 試験Bの段0をPankで書いた時の、断られた理由（2026-12-27、main ba1dbf77）
要求の中身と解は、ここには置かない。数と理由は #2568 のTrack Mのコメント。
- `limit.nl`：正しい確かめがあるのに `PROOF-SEARCH-LIMIT` で断られる例。`limit_ok.nl`：確かめを2つに分けると通る版。
- 試し方：`newlangc --check limit.nl`
