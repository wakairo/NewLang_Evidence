extern(c) type Source;
extern(c, struct sink_s) type Sink;
unchecked extern(c) fn source_next(s: ref<write,Source>, out: ref<write,u8>) -> bool;
unchecked extern(c) fn sink_put(k: ref<write,Sink>, v: u8) -> bool;
export(c) fn pump(nonnull s: ref<write,Source>, nonnull k: ref<write,Sink>, limit: usize) -> usize {
    let cell = u8(0);
    let moved = loop (i = usize(0)) {
        if (i < limit) {
            let more = loan_write(cell) { |w| source_next(s, w) };
            if (more) {
                if (sink_put(k, cell)) { continue(i + usize(1)); } else { break i; }
            } else { break i; }
        } else { break i; }
    };
    moved
}
