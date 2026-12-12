#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <time.h>

#ifdef _OPENMP
#include <omp.h>
#endif

// ========================================================
// 只需要改这一行数字：
// 1亿 = 100000000ULL, 100亿 = 10000000000ULL
#define N 100000000000ULL
// ========================================================

#define MAXK 64
typedef struct { uint64_t Q, R, count; } Stat;

static inline void add(Stat *arr, int *n, uint64_t Q, uint64_t R) {
    for (int i = 0; i < *n; i++)
        if (arr[i].Q == Q && arr[i].R == R) { arr[i].count++; return; }
    if (*n < MAXK) { arr[*n].Q = Q; arr[*n].R = R; arr[*n].count = 1; (*n)++; }
}

static inline void merge(Stat *dst, int *dn, Stat *src, int sn) {
    for (int i = 0; i < sn; i++) {
        int found = 0;
        for (int j = 0; j < *dn; j++) {
            if (dst[j].Q == src[i].Q && dst[j].R == src[i].R) {
                dst[j].count += src[i].count; found = 1; break;
            }
        }
        if (!found && *dn < MAXK) { dst[*dn] = src[i]; (*dn)++; }
    }
}

int main() {
    uint64_t total = (N - 5) / 2 + 1;
    printf("Scan odd n in [5, %llu], total %llu values\n", N, total);

#ifdef _OPENMP
    int nthreads = omp_get_num_procs();
    omp_set_num_threads(nthreads);
    printf("OpenMP enabled, using %d threads\n\n", nthreads);
#else
    printf("!!! OpenMP NOT enabled, running single thread !!!\n\n");
#endif
    fflush(stdout);

    time_t start = time(NULL);
    Stat gc[MAXK], gz[MAXK];
    int ngc = 0, ngz = 0;
    uint64_t max_steps = 0;

    uint64_t progress_step = 100000000ULL;
    if (total < progress_step) progress_step = total;
    uint64_t next_print = progress_step;
    uint64_t done = 0;

#ifdef _OPENMP
    #pragma omp parallel
#endif
    {
        Stat lc[MAXK], lz[MAXK];
        int nlc = 0, nlz = 0;
        uint64_t lmax = 0, local_done = 0;

#ifdef _OPENMP
        #pragma omp for schedule(dynamic, 1000000)
#endif
        for (uint64_t n = 5; n <= N; n += 2) {
            uint64_t Q = (n - 1) / 2, R = 1, steps = 0;
            int cr = 0, zr = 0;
            while (!(cr && zr)) {
                if (!cr && Q <= R) { add(lc, &nlc, Q, R); cr = 1; }
                if (!zr && Q == 0) { add(lz, &nlz, 0, R); zr = 1; }
                if (R & 1) { Q = 3 * Q; R = 3 * R + 1; }
                else { uint64_t e = Q & 1; Q >>= 1; R = (R >> 1) + e; }
                steps++;
            }
            if (steps > lmax) lmax = steps;

            local_done++;
            // 从每 10 万改成每 1000 万才做一次全局 atomic
            if (local_done >= 10000000ULL) {
                uint64_t cur_done;
#ifdef _OPENMP
                #pragma omp atomic capture
#endif
                { done += local_done; cur_done = done; }
                local_done = 0;

                if (cur_done >= next_print) {
#ifdef _OPENMP
                    #pragma omp critical
#endif
                    {
                        if (cur_done >= next_print) {
                            printf("[%5.1f%%] %llu / %llu  time %.0fs\n",
                                   100.0 * cur_done / total, cur_done, total,
                                   difftime(time(NULL), start));
                            fflush(stdout);
                            while (next_print <= cur_done) next_print += progress_step;
                        }
                    }
                }
            }
        }

#ifdef _OPENMP
        #pragma omp critical
#endif
        {
            merge(gc, &ngc, lc, nlc);
            merge(gz, &ngz, lz, nlz);
            if (lmax > max_steps) max_steps = lmax;
        }
    }

    printf("\nDone in %.0f seconds. Max steps: %llu\n\n",
           difftime(time(NULL), start), max_steps);

    printf("First crossing points (Q,R):\n");
    for (int i = 0; i < ngc; i++)
        printf("  (%llu,%llu) count=%llu\n", gc[i].Q, gc[i].R, gc[i].count);

    printf("\nFirst Q=0 points (0,R):\n");
    for (int i = 0; i < ngz; i++)
        printf("  (0,%llu) count=%llu\n", gz[i].R, gz[i].count);

    return 0;
}