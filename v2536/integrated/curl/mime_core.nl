// curl 8.24.0 lib/mime.c mime_file_read（c16）。元は v2526/reshape/c16.nl。変えたのは入口の名前だけ（curl に file_read がある）
extern(c) type curl_mimepart;
unchecked extern(c) fn open_part(p: ref<write,curl_mimepart>) -> i32;
unchecked extern(c) fn read_part(p: ref<write,curl_mimepart>, to: span<write,u8>, got: ref<write,usize>) -> bool;
export(c) fn mime_file_read_core(nonnull p: ref<write,curl_mimepart>, nonnull to: span<write,u8>) -> usize {
    if (len(to) == usize(0)) { return usize(18446744073709551614); } else { unit };
    if (open_part(p) != i32(0)) { return usize(18446744073709551615); } else { unit };
    let got = usize(0);
    let bad = loan_write(got) { |g| read_part(p, to, g) };
    if (bad) { usize(18446744073709551615) } else { got }
}
