"""Create ordinary §24 cases to constrain Break contents after merging branches."""
from pathlib import Path
from textwrap import dedent
import json

root=Path(__file__).resolve().parent/'inputs'
spec={}
TRACE={'0':'A1 F1 A2 F2','1':'N1 A2 F2','2':'A1 F1 N2'}

def add(name,source,verdict,want,trace=None):
    if source is not None:
        (root/'raw'/f'{name}.nl').write_text(dedent(source).strip()+'\n')
    spec[f'raw/{name}']={'language':verdict,'expected':want}
    if trace is not None:
        spec[f'raw/{name}']['trace']=trace

add('published-break-write',None,'accept','公開原本: Breakでバイト7を書き退出後に7を読み、同じDomainを終了',
    {'0':'A1 F1','1':'N1'})

BRANCHES='''
    struct Backing { width: u64 }
    struct Progress { turns: usize, seat: LifetimeDomain, mark: u8 }
    fn observe(upper: bool) -> unit {
        match try_allocate_one<Backing>() {
            None => { unit },
            Some(gift) => {
                let OneBacking { allocation: own, raw: bytes } = gift;
                loan_read(bytes) { |s| storage_write_byte(s, usize(0), byte(u8(101))); unit };
                let first = Progress { turns: usize(0), seat: lifetime_domain(), mark: u8(11) };
                let last = loop (current = first) {
                    let Progress { turns, seat, mark } = current;
                    if (turns < usize(2)) {
                        continue(Progress { turns: turns + usize(1), seat: seat, mark: u8(42) });
                    } else {
                        if (upper) {
                            loan_read(bytes) { |a|
                                storage_write_byte(a, usize(1), byte(u8(53)));
                                storage_write_byte(a, usize(2), byte(u8(97)));
                                unit
                            };
                            break Progress { turns: turns, seat: seat, mark: mark };
                        } else {
                            loan_read(bytes) { |b|
                                @SIDE@
                                storage_write_byte(b, usize(2), byte(u8(97)));
                                unit
                            };
                            break Progress { turns: turns, seat: seat, mark: mark };
                        }
                    }
                };
                let a = loan_read(bytes) { |s| u8(storage_read_byte(s, usize(0))) };
                let b = loan_read(bytes) { |s| u8(storage_read_byte(s, usize(1))) };
                let c = loan_read(bytes) { |s| u8(storage_read_byte(s, usize(2))) };
                assert(a == u8(101) && c == u8(97));
                if (upper) { assert(b == u8(53)) } else { assert(b == u8(149)) };
                deallocate(own, bytes);
                let Progress { turns: count, seat: life, mark: final } = last;
                assert(count == usize(2) && final == u8(42));
                finalize_domain(life)
            },
        }
    }
    fn main() -> unit { observe(true); observe(false); }
'''
add('two-break-bytes',BRANCHES.replace('@SIDE@','storage_write_byte(b, usize(1), byte(u8(149)));'),
    'accept','両方のBreakでbyte1を初期化、具体値53と149。初期byte0=101と両辺のbyte2=97を保持',TRACE)
add('partly-initialized-break',BRANCHES.replace('@SIDE@',''),
    'reject','一方の到達Breakでbyte1は未指定。byte2が両分岐で有効でもbyte1の読取りを拒否')

add('continue-and-break-bytes','''
    struct Block { token: u64 }
    struct Count { progress: usize, epoch: LifetimeDomain }
    fn main() -> unit {
        match try_allocate_one<Block>() {
            None => { unit },
            Some(grant) => {
                let OneBacking { allocation, raw } = grant;
                loan_read(raw) { |s| storage_write_byte(s, usize(0), byte(u8(19))); unit };
                let starting = Count { progress: usize(0), epoch: lifetime_domain() };
                let final = loop (state = starting) {
                    let Count { progress, epoch } = state;
                    if (progress < usize(4)) {
                        loan_read(raw) { |s|
                            storage_write_byte(s, usize(0), byte(u8(37)));
                            unit
                        };
                        let next = Count { progress: progress + usize(1), epoch: epoch };
                        continue(next);
                    } else {
                        loan_read(raw) { |s|
                            storage_write_byte(s, usize(1), byte(u8(91)));
                            unit
                        };
                        break Count { progress: progress, epoch: epoch };
                    }
                };
                let after_continue = loan_read(raw) { |s| u8(storage_read_byte(s, usize(0))) };
                let after_break = loan_read(raw) { |s| u8(storage_read_byte(s, usize(1))) };
                assert(after_continue == u8(37) && after_break == u8(91));
                deallocate(allocation, raw);
                let Count { progress: steps, epoch: finish } = final;
                assert(steps == usize(4));
                finalize_domain(finish)
            },
        }
    }
''','accept','Continueで初期化済みbyte0を37に変更、Breakでbyte1を91に初期化。退出後37と91',
    {'0':'A1 F1','1':'N1'})

RETURN = '''
    struct Binary { payload: u64 }
    struct Frame { domain: LifetimeDomain, step: usize }
    fn run(go_home: bool) -> usize {
        match try_allocate_one<Binary>() {
            None => { usize(8) },
            Some(gift) => {
                let OneBacking { allocation: keep, raw: memory } = gift;
                let start = Frame { domain: lifetime_domain(), step: usize(0) };
                let last = loop (state = start) {
                    let Frame { domain, step } = state;
                    if (step < usize(3)) {
                        continue(Frame { domain: domain, step: step + usize(1) });
                    } else {
                        if (go_home) {
                            deallocate(keep, memory);
                            finalize_domain(domain);
                            return usize(49);
                        } else {
                            loan_read(memory) { |b|
                                storage_write_byte(b, usize(3), byte(u8(72)));
                                unit
                            };
                            break Frame { domain: domain, step: step };
                        }
                    }
                };
                let byte_seen = loan_read(memory) { |a| u8(storage_read_byte(a, usize(3))) };
                assert(byte_seen == u8(72));
                deallocate(keep, memory);
                let Frame { domain: last_domain, step: count } = last;
                assert(count == usize(3));
                finalize_domain(last_domain);
                usize(72)
            },
        }
    }
    fn main() -> unit {
        let early = run(true);
        let full = run(false);
        assert(early == usize(49) || early == usize(8));
        assert(full == usize(72) || full == usize(8));
    }
'''
add('return-separate-from-break',RETURN,'accept','Returnで49と実責務の終了。通常Breakのみbyte3=72へ到達。確保失敗は8',TRACE)

(root/'oracle.json').write_text(json.dumps(spec,ensure_ascii=False,indent=2)+'\n')
