"""Create independent controls from the same-origin and iteration rules."""
from pathlib import Path
from textwrap import dedent
import json

root=Path('inputs')
oracle={}
def case(name, source, expected, value, **extra):
    if source is not None:
        text='\n'.join(line.rstrip() for line in dedent(source).strip().splitlines())
        (root/'owner'/f'{name}.nl').write_text(text+'\n')
    oracle['owner/'+name]={'language':expected,'expected':value,**extra}

case('c-original',None,'accept','C原本そのまま: 0→1→2→3、Breakの積を分解し同じDomainを終了')
case('c-outside',None,'accept','外側配置の対照: loop結果とfieldが3、正常終了')
case('m-two-slots',None,'reject','M原本はownerとboolの別々のloop引数。今回の単一引数範囲外', boundary=True, normative='valid')

case('all-edges', '''
    struct Travel { last: u8, clock: LifetimeDomain, turns: usize, sticky: bool }
    fn journey(prefer: bool, limit: usize) -> Travel {
        let start = Travel { last: u8(13), clock: lifetime_domain(), turns: usize(0), sticky: false };
        loop (entry = start) {
            let Travel { last, clock, turns, sticky } = entry;
            if (turns < limit) {
                let next_turn = turns + usize(1);
                if (prefer && !sticky) {
                    continue(Travel { last: u8(41), clock: clock, turns: next_turn, sticky: true });
                } else {
                    let fresh = Travel { last: u8(86), clock: clock, turns: next_turn, sticky: sticky };
                    continue(fresh);
                }
            } else {
                break Travel { last: last, clock: clock, turns: turns, sticky: sticky };
            }
        }
    }
    fn forwarded(prefer: bool, limit: usize) -> Travel { journey(prefer, limit) }
    fn main() -> unit {
        let Travel { last: a, clock: da, turns: na, sticky: sa } = forwarded(true, usize(0));
        let Travel { last: b, clock: db, turns: nb, sticky: sb } = forwarded(true, usize(1));
        let Travel { last: c, clock: dc, turns: nc, sticky: sc } = forwarded(true, usize(4));
        let Travel { last: d, clock: dd, turns: nd, sticky: sd } = forwarded(false, usize(4));
        assert(a == u8(13) && na == usize(0) && !sa);
        assert(b == u8(41) && nb == usize(1) && sb);
        assert(c == u8(86) && nc == usize(4) && sc);
        assert(d == u8(86) && nd == usize(4) && !sd);
        finalize_domain(da);
        finalize_domain(db);
        finalize_domain(dc);
        finalize_domain(dd)
    }
''','accept','0周と4周、二つのContinueとBreak。値13,41,86,86、元Domainを各一度だけ終了')

case('return-or-break', '''
    struct Report { token: LifetimeDomain, step: usize, payload: u8 }
    fn leave(early: bool) -> u8 {
        let first = Report { token: lifetime_domain(), step: usize(0), payload: u8(25) };
        let retained = loop (each = first) {
            let Report { token, step, payload } = each;
            if (step == usize(0)) {
                let next = Report { token: token, step: usize(1), payload: u8(67) };
                continue(next);
            } else {
                if (early) {
                    finalize_domain(token);
                    return payload;
                } else {
                    break Report { token: token, step: step, payload: u8(90) };
                }
            }
        };
        let Report { token: end, step: ran, payload: answer } = retained;
        assert(ran == usize(1));
        finalize_domain(end);
        answer
    }
    fn main() -> unit {
        let a = leave(true);
        let b = leave(false);
        assert(a == u8(67) && b == u8(90));
    }
''','accept','Continue後にReturnの67とBreakの90。各出口で実Domainを一度終了')

FRAME = '''
    struct Batch { clock: LifetimeDomain, count: usize, tag: u8 }
    fn main() -> unit {
        match try_allocate_one<u8>() {
            None => { unit },
            Some(grant) => {
                let OneBacking { allocation: a, raw: raw } = grant;
                let slot = into_slot<u8>(raw);
                let d = lifetime_domain();
                let item = loan_read(d) { |s| initialize(slot, u8(61), s) };
                let initial = Batch { clock: d, count: usize(0), tag: u8(17) };
                let end = loop (working = initial) {
                    let Batch { clock, count, tag } = working;
                    if (count < usize(4)) {
                        let next = Batch { clock: clock, count: count + usize(1), tag: u8(74) };
                        continue(next);
                    } else {
                        break Batch { clock: clock, count: count, tag: tag };
                    }
                };
                let Batch { clock: final, count: passes, tag: label } = end;
                let extracted = loan_read(final) { |s| read(ref_from_ptr(read, item, s)) };
                assert(extracted == u8(61) && label == u8(74) && passes == usize(4));
                @FINISH@
            },
        }
    }
'''
case('governed-frame',FRAME.replace('@FINISH@', '''
                let empty = loan_exclusive_read(final) { |s| destroy(item, s) };
                finalize_domain(final);
                deallocate(a, erase_slot<u8>(empty))
'''),'accept','同一Domainで外側の実配置から61を読める。成功と最初の確保失敗',trace={'0':'A1 F1','1':'N1'})
case('governed-root-left',FRAME.replace('@FINISH@', '''
                finalize_domain(final);
                a
'''),'reject','外側の実配置がliveのまま同一Domainを終えようとして拒否',diagnostic_purpose='governed-root-live')

case('disjoint-held-loan', '''
    struct March { life: LifetimeDomain, count: usize }
    fn main() -> unit {
        let spare = u8(75);
        let k = loan_read(spare) { |view|
            let start = March { life: lifetime_domain(), count: usize(0) };
            let result = loop (work = start) {
                let March { life, count } = work;
                let seen = read(view);
                assert(seen == u8(75));
                if (count < usize(4)) {
                    continue(March { life: life, count: count + usize(1) });
                } else {
                    finalize_domain(life);
                    break count;
                }
            };
            let still = read(view);
            assert(still == u8(75));
            result
        };
        assert(k == usize(4));
    }
''','accept','実out-of-loop read loanと元の権限を維持したまま4周',boundary=True)

RANGE = '''
    struct Packet { payload: usize, token: LifetimeDomain, updated: bool }
    fn step(first: bool) -> usize {
        let opened = Packet { payload: usize(4), token: lifetime_domain(), updated: false };
        loop (state = opened) {
            let Packet { payload, token, updated } = state;
            if (!updated) {
                if (first) {
                    continue(Packet { payload: usize(18446744073709551615), token: token, updated: true });
                } else {
                    continue(Packet { payload: usize(12), token: token, updated: true });
                }
            } else {
                let answer = @ARITH@;
                finalize_domain(token);
                break answer;
            }
        }
    }
    fn main() -> unit {
        let a = step(false);
        let b = step(true);
        assert(a == usize(13));
        assert(b == usize(18446744073709551615));
    }
'''
case('guard-each-edge',RANGE.replace('@ARITH@','if (payload < usize(18446744073709551615)) { payload + usize(1) } else { payload }'),
     'accept','二つの辺から来る13とSIZE_MAXを毎周検査')
case('later-range',RANGE.replace('@ARITH@','payload + usize(1)'),
     'reject','片方の二周目のSIZE_MAX+1を拒否。入口の4は証明に使えない',diagnostic_purpose='later-arithmetic')
case('old-value-wrong-branch',RANGE.replace('@ARITH@',
     'if (payload == usize(18446744073709551615)) { payload + usize(1) } else { payload }'),
     'reject','初回の4から到達不能に見える二周目の枝に実際は入る',diagnostic_purpose='reachable-new-arm')

SIMPLE = '''
    struct Mark { hold: LifetimeDomain, digit: usize }
    fn work(fast: bool) -> usize {
        @OUTER@
        let initial = Mark { hold: lifetime_domain(), digit: usize(0) };
        loop (state = initial) {
            let Mark { hold, digit } = state;
            if (digit < usize(3)) {
                @REPEAT@
            } else {
                @FINISH@
            }
        }
    }
    fn main() -> unit {
        let a = work(true);
        let b = work(false);
        assert(a == usize(3) && b == usize(3));
    }
'''
def simple(repeat, finish='finalize_domain(hold); break digit;', outer=''):
    return SIMPLE.replace('@OUTER@',outer).replace('@REPEAT@',repeat).replace('@FINISH@',finish)
next_value='continue(Mark { hold: hold, digit: digit + usize(1) });'
case('fresh-other-domain',simple('finalize_domain(hold); continue(Mark { hold: lifetime_domain(), digit: digit + usize(1) });'),
     'reject','同じ型の新Domainへ交代。今回のsame-origin範囲外',boundary=True,normative='outside-lower-bound')
case('outer-owner-lost',simple('if (fast) { finalize_domain(other); } else { unit }; '+next_value,
     'finalize_domain(hold); finalize_domain(other); break digit;', 'let other = lifetime_domain();'),
     'reject','外側のnon-CopyのavailabilityがContinueの片方で変わる',diagnostic_purpose='outer-affine')
case('double-consume',simple('let fresh = Mark { hold: hold, digit: digit + usize(1) }; finalize_domain(hold); continue(fresh);'),
     'reject','旧Domainの移転後に元の束縛から再消費',diagnostic_purpose='moved-value')
case('break-unhandled',simple(next_value,'if (fast) { finalize_domain(hold); break digit; } else { break digit; }'),
     'reject','実到達する片側のBreakでDomain未処理',diagnostic_purpose='break-obligation')
case('old-wrapper-reused',simple('let fresh = Mark { hold: hold, digit: digit + usize(1) }; continue(state);'),
     'reject','分解で消費した旧積をContinueに使う',diagnostic_purpose='moved-wrapper')
case('two-owners', '''
    struct Mark { one: LifetimeDomain, two: LifetimeDomain, digit: usize }
    fn main() -> unit {
        let start = Mark { one: lifetime_domain(), two: lifetime_domain(), digit: usize(0) };
        let n = loop (current = start) {
            let Mark { one, two, digit } = current;
            if (digit < usize(2)) {
                continue(Mark { one: one, two: two, digit: digit + usize(1) });
            } else {
                finalize_domain(one);
                finalize_domain(two);
                break digit;
            }
        };
        assert(n == usize(2));
    }
''','reject','二つの実Domainの再構成は今回の範囲外',boundary=True,normative='outside-lower-bound')

case('active-wrapper-loan', '''
    struct Mark { hold: LifetimeDomain, digit: usize }
    fn main() -> unit {
        let start = Mark { hold: lifetime_domain(), digit: usize(0) };
        let n = loop (current = start) {
            loan_read(current@digit) { |r|
                let Mark { hold, digit } = current;
                let seen = read(r);
                if (seen < usize(2)) {
                    continue(Mark { hold: hold, digit: digit + usize(1) });
                } else {
                    finalize_domain(hold);
                    break digit;
                }
            }
        };
        assert(n == usize(2));
    }
''','reject','旧wrapperのfield loanがliveなまま分解する形。scope／依存又は未選択の境界',boundary=True)

(root/'oracle.json').write_text(json.dumps(oracle,indent=2,ensure_ascii=False)+'\n')
