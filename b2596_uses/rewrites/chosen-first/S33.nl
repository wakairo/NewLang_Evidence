fn hang(nodes: span<write,Node>, at: usize, key: i32, added: usize) -> bool {
    loop (here = at) {
        if (here >= len(nodes)) { return false; } else { };
        let Node { key: other, left, right } = read(element(nodes, here));
        if (other == key) { return false; } else { };
        let goes_left = key < other;
        let next = if (goes_left) { left } else { right };
        if (next != usize(0)) { continue(next); } else { };
        let node = if (goes_left) { Node { key: other, left: added, right: right } } else { Node { key: other, left: left, right: added } };
        store(element(nodes, here), node);
        return true;
    }
}
