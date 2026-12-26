## shapes
| column | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| L | 677 | 580 | 575 | 5 | 97 | 0 |
| place | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| form | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| carry | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| axis | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| expected | layer | class | code | n |
| --- | --- | --- | --- | ---: |
| safe | NATIVE | ok |  | 580 |
| safe | CHECK | precision | SPAN-SUBSPAN-BOUNDS | 39 |
| safe | CHECK | precision | USIZE-SUBTRACTION-PRECISION | 33 |
| safe | CHECK | precision | SPAN-ELEMENT-BOUNDS | 25 |
| unsafe | CHECK | precision | SPAN-SUBSPAN-BOUNDS | 244 |
| unsafe | CHECK | precision | USIZE-SUBTRACTION-PRECISION | 225 |
| unsafe | CHECK | precision | SPAN-ELEMENT-BOUNDS | 208 |

## loops
| column | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 384 | 261 | 235 | 26 | 123 | 0 |
| B | 16 | 16 | 16 | 0 | 0 | 0 |
| G | 52 | 43 | 43 | 0 | 9 | 0 |
| place | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| form | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| carry | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| axis | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| expected | layer | class | code | n |
| --- | --- | --- | --- | ---: |
| safe | NATIVE | ok |  | 320 |
| safe | CHECK | precision | SPAN-ELEMENT-BOUNDS | 123 |
| safe | CHECK | precision | USIZE-ADDITION-PRECISION | 9 |
| unsafe | CHECK | precision | SPAN-ELEMENT-BOUNDS | 388 |
| unsafe | CHECK | precision | USIZE-SUBTRACTION-PRECISION | 48 |
| unsafe | CHECK | precision | INTEGER-ARITHMETIC-PRECISION | 16 |

## places
| column | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 480 | 432 | 432 | 0 | 48 | 0 |
| place | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| form | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| carry | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| axis | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| expected | layer | class | code | n |
| --- | --- | --- | --- | ---: |
| safe | NATIVE | ok |  | 432 |
| safe | CHECK | precision | USIZE-SUBTRACTION-PRECISION | 16 |
| safe | CHECK | precision | SPAN-ELEMENT-BOUNDS | 16 |
| safe | CHECK | precision | SPAN-SUBSPAN-BOUNDS | 16 |
| unsafe | CHECK | precision | SPAN-SUBSPAN-BOUNDS | 160 |
| unsafe | CHECK | precision | USIZE-SUBTRACTION-PRECISION | 160 |
| unsafe | CHECK | precision | SPAN-ELEMENT-BOUNDS | 160 |

## copy
| column | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 173 | 142 | 142 | 0 | 31 | 0 |
| place | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A Array<u16,3> | 13 | 8 | 8 | 0 | 5 | 0 |
| A D | 24 | 20 | 20 | 0 | 4 | 0 |
| form | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| carry | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| axis | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| expected | layer | class | code | n |
| --- | --- | --- | --- | ---: |
| safe | NATIVE | ok |  | 142 |
| safe | CHECK | host | P3-RESOURCE-LIMIT | 31 |
| unsafe | CHECK | precision | SPAN-COPY-LENGTH | 94 |
| unsafe | CHECK | precision | SPAN-SUBSPAN-BOUNDS | 40 |
| unsafe | CHECK | precision | INTEGER-ARITHMETIC-PRECISION | 12 |
| unsafe | CHECK | precision | SPAN-ELEMENT-BOUNDS | 12 |
| unsafe | CHECK | precision | USIZE-DIVISION-NONZERO | 12 |
| unsafe | CHECK | semantic | SPAN-COPY-WRITE | 2 |
| unsafe | CHECK | semantic | P3-USE-AFTER-CONSUME | 1 |

## split
| column | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 31 | 31 | 31 | 0 | 0 | 0 |
| place | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A Array<u16,3> | 5 | 5 | 5 | 0 | 0 | 0 |
| A D | 4 | 4 | 4 | 0 | 0 | 0 |
| form | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| carry | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| axis | pairs | safe: runs | shown | other stop | no evidence | ACCEPTED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| expected | layer | class | code | n |
| --- | --- | --- | --- | ---: |
| safe | NATIVE | ok |  | 31 |
| unsafe | CHECK | precision | SPAN-COPY-LENGTH | 21 |
| unsafe | CHECK | precision | SPAN-SUBSPAN-BOUNDS | 10 |

## functions
| function | placed | command | ok | split | C refuses | no proof | shown | other stop | no evidence | WRONG |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bad call | bad call | c17 | 166 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| bad call | bad call | check | 166 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| right | call: a part of an array | c17 | 48 | 0 | 0 | 4 | 0 | 0 | 0 | 0 |
| right | call: a part of an array | check | 48 | 0 | 0 | 4 | 0 | 0 | 0 | 0 |
| right | call: a part of an array | native | 48 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| right | call: all lengths | c17 | 58 | 0 | 0 | 4 | 0 | 0 | 0 | 0 |
| right | call: all lengths | check | 58 | 0 | 0 | 4 | 0 | 0 | 0 | 0 |
| right | call: all lengths | native | 58 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| right | call: empty | c17 | 48 | 0 | 0 | 4 | 0 | 0 | 0 | 0 |
| right | call: empty | check | 48 | 0 | 0 | 4 | 0 | 0 | 0 | 0 |
| right | call: empty | native | 48 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| right | call: one element | c17 | 48 | 0 | 0 | 4 | 0 | 0 | 0 | 0 |
| right | call: one element | check | 48 | 0 | 0 | 4 | 0 | 0 | 0 | 0 |
| right | call: one element | native | 48 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| right | call: other values | c17 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| right | call: other values | check | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| right | call: other values | native | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| right | call: usual | c17 | 58 | 0 | 0 | 4 | 0 | 0 | 0 | 0 |
| right | call: usual | check | 58 | 0 | 0 | 4 | 0 | 0 | 0 | 0 |
| right | call: usual | native | 58 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| right | called, main empty | c17 | 58 | 0 | 0 | 4 | 0 | 0 | 0 | 0 |
| right | called, main empty | check | 58 | 0 | 0 | 4 | 0 | 0 | 0 | 0 |
| right | called, main empty | native | 58 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| right | called, no main | check | 58 | 0 | 0 | 4 | 0 | 0 | 0 | 0 |
| right | declaration after | c17 | 58 | 0 | 0 | 4 | 0 | 0 | 0 | 0 |
| right | declaration after | check | 58 | 0 | 0 | 4 | 0 | 0 | 0 | 0 |
| right | declaration after | native | 58 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| right | declaration before | c17 | 58 | 0 | 0 | 4 | 0 | 0 | 0 | 0 |
| right | declaration before | check | 58 | 0 | 0 | 4 | 0 | 0 | 0 | 0 |
| right | declaration before | native | 58 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| right | definition | c17 | 58 | 0 | 0 | 4 | 0 | 0 | 0 | 0 |
| right | definition | check | 58 | 0 | 0 | 4 | 0 | 0 | 0 | 0 |
| right | definition | native | 58 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| right | export, called | c17 | 58 | 0 | 0 | 4 | 0 | 0 | 0 | 0 |
| right | export, called | check | 58 | 0 | 0 | 4 | 0 | 0 | 0 | 0 |
| right | export, called | library | 58 | 0 | 0 | 4 | 0 | 0 | 0 | 0 |
| right | export, called | native | 58 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| right | export, called | object | 58 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| right | export, main empty | c17 | 58 | 0 | 0 | 4 | 0 | 0 | 0 | 0 |
| right | export, main empty | check | 58 | 0 | 0 | 4 | 0 | 0 | 0 | 0 |
| right | export, main empty | library | 58 | 0 | 0 | 4 | 0 | 0 | 0 | 0 |
| right | export, main empty | native | 58 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| right | export, main empty | object | 58 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| right | export, no main | check | 58 | 0 | 0 | 4 | 0 | 0 | 0 | 0 |
| right | export, no main | library | 58 | 0 | 0 | 4 | 0 | 0 | 0 | 0 |
| right | export, no main | object | 58 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| right | main first | c17 | 58 | 0 | 0 | 4 | 0 | 0 | 0 | 0 |
| right | main first | check | 58 | 0 | 0 | 4 | 0 | 0 | 0 | 0 |
| right | main first | native | 58 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| right | no main | check | 58 | 0 | 0 | 4 | 0 | 0 | 0 | 0 |
| right | renamed: early names | c17 | 58 | 0 | 0 | 4 | 0 | 0 | 0 | 0 |
| right | renamed: early names | check | 58 | 0 | 0 | 4 | 0 | 0 | 0 | 0 |
| right | renamed: early names | native | 58 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| right | renamed: late names | c17 | 58 | 0 | 0 | 4 | 0 | 0 | 0 | 0 |
| right | renamed: late names | check | 58 | 0 | 0 | 4 | 0 | 0 | 0 | 0 |
| right | renamed: late names | native | 58 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| right | thirty more functions | c17 | 58 | 0 | 0 | 4 | 0 | 0 | 0 | 0 |
| right | thirty more functions | check | 58 | 0 | 0 | 4 | 0 | 0 | 0 | 0 |
| right | thirty more functions | native | 58 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| right | through a function | c17 | 58 | 0 | 0 | 4 | 0 | 0 | 0 | 0 |
| right | through a function | check | 58 | 0 | 0 | 4 | 0 | 0 | 0 | 0 |
| right | through a function | native | 58 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| right | through two functions | c17 | 58 | 0 | 0 | 4 | 0 | 0 | 0 | 0 |
| right | through two functions | check | 58 | 0 | 0 | 4 | 0 | 0 | 0 | 0 |
| right | through two functions | native | 58 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| wrong | call: a part of an array | c17 | 0 | 0 | 0 | 0 | 64 | 0 | 4 | 0 |
| wrong | call: a part of an array | check | 0 | 0 | 0 | 0 | 64 | 0 | 4 | 0 |
| wrong | call: all lengths | c17 | 0 | 0 | 0 | 0 | 74 | 0 | 4 | 0 |
| wrong | call: all lengths | check | 0 | 0 | 0 | 0 | 74 | 0 | 4 | 0 |
| wrong | call: empty | c17 | 0 | 0 | 0 | 0 | 64 | 0 | 4 | 0 |
| wrong | call: empty | check | 0 | 0 | 0 | 0 | 64 | 0 | 4 | 0 |
| wrong | call: one element | c17 | 0 | 0 | 0 | 0 | 64 | 0 | 4 | 0 |
| wrong | call: one element | check | 0 | 0 | 0 | 0 | 64 | 0 | 4 | 0 |
| wrong | call: other values | c17 | 0 | 0 | 0 | 0 | 10 | 0 | 0 | 0 |
| wrong | call: other values | check | 0 | 0 | 0 | 0 | 10 | 0 | 0 | 0 |
| wrong | call: usual | c17 | 0 | 0 | 0 | 0 | 74 | 0 | 4 | 0 |
| wrong | call: usual | check | 0 | 0 | 0 | 0 | 74 | 0 | 4 | 0 |
| wrong | called, main empty | c17 | 0 | 0 | 0 | 0 | 74 | 0 | 4 | 0 |
| wrong | called, main empty | check | 0 | 0 | 0 | 0 | 74 | 0 | 4 | 0 |
| wrong | called, no main | check | 0 | 0 | 0 | 0 | 74 | 0 | 4 | 0 |
| wrong | declaration after | c17 | 0 | 0 | 0 | 0 | 74 | 0 | 4 | 0 |
| wrong | declaration after | check | 0 | 0 | 0 | 0 | 74 | 0 | 4 | 0 |
| wrong | declaration before | c17 | 0 | 0 | 0 | 0 | 74 | 0 | 4 | 0 |
| wrong | declaration before | check | 0 | 0 | 0 | 0 | 74 | 0 | 4 | 0 |
| wrong | definition | c17 | 0 | 0 | 0 | 0 | 74 | 0 | 4 | 0 |
| wrong | definition | check | 0 | 0 | 0 | 0 | 74 | 0 | 4 | 0 |
| wrong | export, called | c17 | 0 | 0 | 0 | 0 | 74 | 0 | 4 | 0 |
| wrong | export, called | check | 0 | 0 | 0 | 0 | 74 | 0 | 4 | 0 |
| wrong | export, called | library | 0 | 0 | 0 | 0 | 74 | 0 | 4 | 0 |
| wrong | export, main empty | c17 | 0 | 0 | 0 | 0 | 74 | 0 | 4 | 0 |
| wrong | export, main empty | check | 0 | 0 | 0 | 0 | 74 | 0 | 4 | 0 |
| wrong | export, main empty | library | 0 | 0 | 0 | 0 | 74 | 0 | 4 | 0 |
| wrong | export, no main | check | 0 | 0 | 0 | 0 | 74 | 0 | 4 | 0 |
| wrong | export, no main | library | 0 | 0 | 0 | 0 | 74 | 0 | 4 | 0 |
| wrong | main first | c17 | 0 | 0 | 0 | 0 | 74 | 0 | 4 | 0 |
| wrong | main first | check | 0 | 0 | 0 | 0 | 74 | 0 | 4 | 0 |
| wrong | no main | check | 0 | 0 | 0 | 0 | 74 | 0 | 4 | 0 |
| wrong | renamed: early names | c17 | 0 | 0 | 0 | 0 | 74 | 0 | 4 | 0 |
| wrong | renamed: early names | check | 0 | 0 | 0 | 0 | 74 | 0 | 4 | 0 |
| wrong | renamed: late names | c17 | 0 | 0 | 0 | 0 | 74 | 0 | 4 | 0 |
| wrong | renamed: late names | check | 0 | 0 | 0 | 0 | 74 | 0 | 4 | 0 |
| wrong | thirty more functions | c17 | 0 | 0 | 0 | 0 | 74 | 0 | 4 | 0 |
| wrong | thirty more functions | check | 0 | 0 | 0 | 0 | 74 | 0 | 4 | 0 |
| wrong | through a function | c17 | 0 | 0 | 0 | 0 | 74 | 0 | 4 | 0 |
| wrong | through a function | check | 0 | 0 | 0 | 0 | 74 | 0 | 4 | 0 |
| wrong | through two functions | c17 | 0 | 0 | 0 | 0 | 74 | 0 | 4 | 0 |
| wrong | through two functions | check | 0 | 0 | 0 | 0 | 74 | 0 | 4 | 0 |

## callers
| function | placed | command | ok | split | C refuses | no proof | shown | other stop | no evidence | WRONG |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| right | call: all lengths | c17 | 70 | 0 | 0 | 39 | 0 | 0 | 0 | 0 |
| right | call: all lengths | check | 70 | 0 | 0 | 39 | 0 | 0 | 0 | 0 |
| right | call: all lengths | native | 70 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| right | called, main empty | c17 | 70 | 0 | 0 | 39 | 0 | 0 | 0 | 0 |
| right | called, main empty | check | 70 | 0 | 0 | 39 | 0 | 0 | 0 | 0 |
| right | called, main empty | native | 70 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| right | definition | c17 | 92 | 0 | 0 | 43 | 0 | 0 | 0 | 0 |
| right | definition | check | 92 | 0 | 0 | 43 | 0 | 0 | 0 | 0 |
| right | definition | native | 92 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| right | main first | c17 | 70 | 0 | 0 | 39 | 0 | 0 | 0 | 0 |
| right | main first | check | 70 | 0 | 0 | 39 | 0 | 0 | 0 | 0 |
| right | main first | native | 70 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| right | renamed: early names | c17 | 70 | 0 | 0 | 39 | 0 | 0 | 0 | 0 |
| right | renamed: early names | check | 70 | 0 | 0 | 39 | 0 | 0 | 0 | 0 |
| right | renamed: early names | native | 70 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| right | renamed: late names | c17 | 70 | 0 | 0 | 39 | 0 | 0 | 0 | 0 |
| right | renamed: late names | check | 70 | 0 | 0 | 39 | 0 | 0 | 0 | 0 |
| right | renamed: late names | native | 70 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| wrong | call: all lengths | c17 | 0 | 0 | 0 | 0 | 54 | 0 | 5 | 0 |
| wrong | call: all lengths | check | 0 | 0 | 0 | 0 | 54 | 0 | 5 | 0 |
| wrong | called, main empty | c17 | 0 | 0 | 0 | 0 | 54 | 0 | 5 | 0 |
| wrong | called, main empty | check | 0 | 0 | 0 | 0 | 54 | 0 | 5 | 0 |
| wrong | definition | c17 | 0 | 0 | 0 | 0 | 76 | 0 | 9 | 0 |
| wrong | definition | check | 0 | 0 | 0 | 0 | 76 | 0 | 9 | 0 |
| wrong | main first | c17 | 0 | 0 | 0 | 0 | 54 | 0 | 5 | 0 |
| wrong | main first | check | 0 | 0 | 0 | 0 | 54 | 0 | 5 | 0 |
| wrong | renamed: early names | c17 | 0 | 0 | 0 | 0 | 54 | 0 | 5 | 0 |
| wrong | renamed: early names | check | 0 | 0 | 0 | 0 | 54 | 0 | 5 | 0 |
| wrong | renamed: late names | c17 | 0 | 0 | 0 | 0 | 54 | 0 | 5 | 0 |
| wrong | renamed: late names | check | 0 | 0 | 0 | 0 | 54 | 0 | 5 | 0 |

## lines
| placed | faults | cause | call | other | ACCEPTED | cause later | call as well |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| call: a part of an array | 64 | 64 | 0 | 0 | 0 | 0 | 0 |
| call: all lengths | 74 | 74 | 0 | 0 | 0 | 0 | 0 |
| call: empty | 64 | 64 | 0 | 0 | 0 | 0 | 0 |
| call: one element | 64 | 64 | 0 | 0 | 0 | 0 | 0 |
| call: other values | 10 | 10 | 0 | 0 | 0 | 0 | 0 |
| call: usual | 74 | 74 | 0 | 0 | 0 | 0 | 0 |
| called, main empty | 74 | 74 | 0 | 0 | 0 | 0 | 0 |
| called, no main | 74 | 74 | 0 | 0 | 0 | 0 | 0 |
| declaration after | 74 | 74 | 0 | 0 | 0 | 0 | 0 |
| declaration before | 74 | 74 | 0 | 0 | 0 | 0 | 0 |
| definition | 74 | 74 | 0 | 0 | 0 | 0 | 0 |
| export, called | 74 | 74 | 0 | 0 | 0 | 0 | 0 |
| export, main empty | 74 | 74 | 0 | 0 | 0 | 0 | 0 |
| export, no main | 74 | 74 | 0 | 0 | 0 | 0 | 0 |
| main first | 74 | 74 | 0 | 0 | 0 | 0 | 0 |
| no main | 74 | 74 | 0 | 0 | 0 | 0 | 0 |
| renamed: early names | 74 | 74 | 0 | 0 | 0 | 0 | 0 |
| renamed: late names | 74 | 74 | 0 | 0 | 0 | 0 | 0 |
| thirty more functions | 74 | 74 | 0 | 0 | 0 | 0 | 0 |
| through a function | 74 | 74 | 0 | 0 | 0 | 0 | 0 |
| through two functions | 74 | 74 | 0 | 0 | 0 | 0 | 0 |
| all | 1460 | 1460 | 0 | 0 | 0 | 0 | 0 |

## hosts
| added function | place | command | accepted | split | one alone is refused | refused | WRONG |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| right | after | c17 | 659 | 3 | 89 | 0 | 0 |
| right | after | check | 699 | 0 | 52 | 0 | 0 |
| right | alone | c17 | 711 | 0 | 40 | 0 | 0 |
| right | alone | check | 751 | 0 | 0 | 0 | 0 |
| right | before | c17 | 659 | 3 | 89 | 0 | 0 |
| right | before | check | 699 | 0 | 52 | 0 | 0 |
| right | exported, after | c17 | 659 | 3 | 89 | 0 | 0 |
| right | exported, after | check | 699 | 0 | 52 | 0 | 0 |
| right | exported, after | library | 699 | 0 | 52 | 0 | 0 |
| right | exported, before | c17 | 659 | 3 | 89 | 0 | 0 |
| right | exported, before | check | 699 | 0 | 52 | 0 | 0 |
| right | exported, before | library | 699 | 0 | 52 | 0 | 0 |
| right | the function alone | c17 | 699 | 0 | 52 | 0 | 0 |
| right | the function alone | check | 699 | 0 | 52 | 0 | 0 |
| wrong | after | c17 | 0 | 0 | 0 | 751 | 0 |
| wrong | after | check | 0 | 0 | 0 | 751 | 0 |
| wrong | before | c17 | 0 | 0 | 0 | 751 | 0 |
| wrong | before | check | 0 | 0 | 0 | 751 | 0 |
| wrong | exported, after | c17 | 0 | 0 | 0 | 751 | 0 |
| wrong | exported, after | check | 0 | 0 | 0 | 751 | 0 |
| wrong | exported, after | library | 0 | 0 | 0 | 751 | 0 |
| wrong | exported, before | c17 | 0 | 0 | 0 | 751 | 0 |
| wrong | exported, before | check | 0 | 0 | 0 | 751 | 0 |
| wrong | exported, before | library | 0 | 0 | 0 | 751 | 0 |

