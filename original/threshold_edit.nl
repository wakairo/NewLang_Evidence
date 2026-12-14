struct ChannelWindow { threshold: usize, ceiling: usize, channel: u8 }
struct ThresholdEdit { settings: ChannelWindow, previous: usize, applied: bool }

fn stage_threshold(original: ChannelWindow, requested: usize) -> ThresholdEdit {
    let ceiling = original@ceiling;
    let eligible = requested < ceiling;
    if (eligible) {
        let previous = loan_write(original@threshold) { |slot| replace(slot, requested) };
        ThresholdEdit { settings: original, previous: previous, applied: eligible }
    } else {
        let current = original@threshold;
        ThresholdEdit { settings: original, previous: current, applied: eligible }
    }
}

fn main() -> unit {
    let current = ChannelWindow { channel: u8(7), ceiling: usize(1024), threshold: usize(288) };
    let staged = stage_threshold(current, usize(513));
    let refused = stage_threshold(current, usize(1024));
    let ThresholdEdit { settings, previous, applied } = staged;
    let staged_threshold = settings@threshold;
    let refused_settings = refused@settings;
    let refused_threshold = refused_settings@threshold;
    let caller_threshold = current@threshold;
    unit
}
