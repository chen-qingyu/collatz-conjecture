/* Collatz 峰值计算的 C 内核，供 ctypes 调用。

 * 只做纯整数运算，避免 Python 解释器的逐次开销：
 *   peaks_u64(seeds, out, count)  批量计算 peak(n) = max_k a_k
 *
 * 调用方需保证 1 <= n <= 10^18（3n+1 在 uint64 内不会溢出）。
 */

#include <stdint.h>
#include <stddef.h>

static uint64_t peak_of(uint64_t n) {
    uint64_t m = n;
    while (n != 1) {
        n = (n & 1) ? n * 3 + 1 : n >> 1;
        if (n > m) {
            m = n;
        }
    }
    return m;
}

void peaks_u64(const uint64_t *seeds, uint64_t *out, size_t count) {
    for (size_t i = 0; i < count; ++i) {
        out[i] = peak_of(seeds[i]);
    }
}
