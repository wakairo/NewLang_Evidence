/* 61: K5。void * を、この関数の中で決まっている本当の型にした。誤りの版の渡し方のまま */
struct aes128_ctx { unsigned k[44]; };
int decrypt_aes128(const struct aes128_ctx *decrypt, const unsigned char *src);
int message(const struct aes128_ctx *decrypt, const unsigned char *src) { return decrypt_aes128(&decrypt, src); }
