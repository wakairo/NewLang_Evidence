unchecked extern(c) fn x_probe() -> bool;
export(c) fn go(ready: bool) -> bool {
    if (ready && x_probe()) { return true; } else { return false; }
}
