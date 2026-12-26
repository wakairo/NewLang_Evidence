// curl 8.24.0 lib/progress.c Curl_pgrsSendPause（c19）。元は v2526/access/c19.nl。変えたのはCの側の綴り
extern(c, struct Curl_easy) type Curl_easy;
unchecked extern(c) fn easy_set_speeder_c(s: ref<write,Curl_easy>, v: u32) -> unit;
unchecked extern(c) fn pgrs_speedinit(s: ref<write,Curl_easy>) -> unit;

export(c) fn Curl_pgrsSendPause(nonnull s: ref<write,Curl_easy>, enable: bool) -> unit {
    if (enable) { unit } else { easy_set_speeder_c(s, u32(0)); pgrs_speedinit(s) }
}
