struct Counter { amount: usize }
struct Mark<A> { flag: u8, item: A }

fn keep(report: Report) -> Report {
    report
}

fn relay(record: Report, choice: Mark<usize>, accept: bool) -> Envelope {
    let incoming = choice@item;
    let previous = loan_write(record@total) { |w| replace(w, incoming) };
    let old_choice = loan_write(choice@item) { |w| replace(w, previous) };
    let reused = choice@item;
    return Envelope {
        code: Counter { amount: reused },
        packet: choice,
        data: Report { valid: accept, total: record@total, tag: record@tag }
    };
}

struct Report { tag: u8, total: usize, valid: bool }
struct Envelope { data: Report, packet: Mark<usize>, code: Counter }

fn main() -> unit {
    let low = usize(1);
    let high = usize(2);
    let accept = low < high;
    let report = Report { valid: accept, total: usize(513), tag: u8(201) };
    let input = Mark<usize> { item: usize(759), flag: u8(19) };
    let result = relay(keep(report), input, accept);
    let Envelope { packet, code, data } = result;
    let Mark<usize> { item, flag } = packet;
    let caller_total = report@total;
    let caller_item = input@item;
    unit
}
