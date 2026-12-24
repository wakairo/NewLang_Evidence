struct State { whave: usize, wnext: usize }

fn get_dictionary(st: ref<read,State>, window: ref<read,Array<u8,16>>, dictionary: ref<write,Array<u8,16>>) -> usize {
    let have = read(st@whave);
    let next = read(st@wnext);
    if (have > usize(16)) { return usize(0); } else { unit };
    if (next > have) { return usize(0); } else { unit };
    let w = array_span(window);
    let d = array_span(dictionary);
    let tail = have - next;
    loop (i = usize(0)) {
        if (i < tail) {
            store(element(d, i), read(element(w, next + i)));
            continue(i + usize(1));
        } else {
            loop (j = usize(0)) {
                if (j < next) {
                    store(element(d, tail + j), read(element(w, j)));
                    continue(j + usize(1));
                } else { return have; }
            }
        }
    }
}

fn main() -> unit { unit }
