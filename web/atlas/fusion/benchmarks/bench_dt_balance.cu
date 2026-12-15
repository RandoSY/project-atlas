#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <cuda_runtime.h>

#define HD __host__ __device__

static void check(cudaError_t e) {
    if (e != cudaSuccess) {
        fprintf(stderr, "CUDA error: %s\n", cudaGetErrorString(e));
        exit(2);
    }
}

struct Result64 { double T, n20, reactivity, stored, alpha, required, no_external; };
struct Result32 { float  T, n20, reactivity, stored, alpha, required, no_external; };

HD double dt_reactivity64(double T) {
    const double theta = T / (1.0 - T * (0.0151361 + T * (0.00460643 - T * 0.000106750)) /
                                    (1.0 + T * (0.0751886 + T * (0.0135 + T * 0.00001366))));
    const double xi = pow(34.3827 * 34.3827 / (4.0 * theta), 1.0 / 3.0);
    return 1e-6 * 1.17302e-9 * theta * sqrt(xi / (1124656.0 * T * T * T)) * exp(-3.0 * xi);
}

HD Result64 evaluate64(double T, double n20) {
    const double n = n20 * 1e20, V = 830.0, H = 50.0;
    const double W = 3.0 * n * V * T * 1.602176634e-16 / 1e6;
    const double sv = dt_reactivity64(T);
    const double A = n * n / 4.0 * sv * V * 3.5 * 1.602176634e-13 / 1e6;
    return {T, n20, sv, W, A, W / (H + A), W / A};
}

HD Result64 sample64(int id, int side) {
    return evaluate64(10.0 + 10.0 * (id / side) / (side - 1),
                      0.5  + 0.5  * (id % side) / (side - 1));
}

HD float dt_reactivity32(float T) {
    const float theta = T / (1.0f - T * (0.0151361f + T * (0.00460643f - T * 0.000106750f)) /
                                    (1.0f + T * (0.0751886f + T * (0.0135f + T * 0.00001366f))));
    const float xi = cbrtf(34.3827f * 34.3827f / (4.0f * theta));
    return 1e-6f * 1.17302e-9f * theta * sqrtf(xi / (1124656.0f * T * T * T)) * expf(-3.0f * xi);
}

HD Result32 evaluate32(float T, float n20) {
    const float V = 830.0f, H = 50.0f;
    const float W = 3.0f * n20 * V * T * 1.602176634e-2f;
    const float sv = dt_reactivity32(T);
    const float A = (n20 * n20 * 0.25f) * (sv * 1e21f) * V * 3.5f * 1.602176634f;
    return {T, n20, sv, W, A, W / (H + A), W / A};
}

HD Result32 sample32(int id, int side) {
    return evaluate32(10.0f + 10.0f * (id / side) / (side - 1),
                      0.5f  + 0.5f  * (id % side) / (side - 1));
}

__global__ void sweep64(Result64 *out, int side, int count) {
    int id = blockIdx.x * blockDim.x + threadIdx.x;
    if (id < count) out[id] = sample64(id, side);
}

__global__ void sweep32(Result32 *out, int side, int count) {
    int id = blockIdx.x * blockDim.x + threadIdx.x;
    if (id < count) out[id] = sample32(id, side);
}

static double median_of(std::vector<double> v) {
    std::sort(v.begin(), v.end());
    return v[v.size() / 2];
}

int main() {
    const int sides[] = {100, 1000, 2000};
    cudaEvent_t ev_start, ev_stop;
    check(cudaEventCreate(&ev_start));
    check(cudaEventCreate(&ev_stop));

    printf("%-6s | %-9s | %-10s | %-12s | %-12s | %-12s | %-12s | %-12s | %-11s | %-11s\n",
           "Side", "Points", "CPU_1T_ms", "GPU64_k_ms", "GPU64_D2H_ms", "GPU32_k_ms",
           "Spd_64k", "Spd_64+D2H", "Spd_32k", "MaxDiff32");
    printf("-------+-----------+------------+--------------+--------------+--------------+--------------+--------------+-------------+------------\n");

    volatile double sink = 0.0;
    for (int s_idx = 0; s_idx < 3; ++s_idx) {
        const int side = sides[s_idx];
        const int count = side * side;
        std::vector<Result64> h_cpu(count), h_gpu64(count);
        std::vector<Result32> h_gpu32(count);

        // 1. CPU 1-thread FP64: 1 warmup + median of 3 runs
        for (int i = 0; i < count; ++i) h_cpu[i] = sample64(i, side);
        sink += h_cpu[count - 1].required;

        std::vector<double> cpu_times;
        for (int r = 0; r < 3; ++r) {
            auto t0 = std::chrono::steady_clock::now();
            for (int i = 0; i < count; ++i) h_cpu[i] = sample64(i, side);
            auto t1 = std::chrono::steady_clock::now();
            sink += h_cpu[r % count].required;
            cpu_times.push_back(std::chrono::duration<double, std::milli>(t1 - t0).count());
        }
        const double cpu_ms = median_of(cpu_times);

        Result64 *d64 = nullptr;
        Result32 *d32 = nullptr;
        check(cudaMalloc((void**)&d64, (size_t)count * sizeof(Result64)));
        check(cudaMalloc((void**)&d32, (size_t)count * sizeof(Result32)));
        const int blocks = (count + 255) / 256;

        // 2. GPU FP64 kernel-only: 1 warmup + median of 5 runs
        sweep64<<<blocks, 256>>>(d64, side, count);
        check(cudaGetLastError());
        check(cudaDeviceSynchronize());

        std::vector<double> gpu64_k_times;
        for (int r = 0; r < 5; ++r) {
            float ms = 0.0f;
            check(cudaEventRecord(ev_start));
            sweep64<<<blocks, 256>>>(d64, side, count);
            check(cudaEventRecord(ev_stop));
            check(cudaEventSynchronize(ev_stop));
            check(cudaEventElapsedTime(&ms, ev_start, ev_stop));
            gpu64_k_times.push_back((double)ms);
        }
        const double gpu64_k_ms = median_of(gpu64_k_times);

        // 3. GPU FP64 kernel + D2H copy: 1 warmup + median of 5 runs
        sweep64<<<blocks, 256>>>(d64, side, count);
        check(cudaMemcpy(h_gpu64.data(), d64, (size_t)count * sizeof(Result64), cudaMemcpyDeviceToHost));

        std::vector<double> gpu64_d2h_times;
        for (int r = 0; r < 5; ++r) {
            float ms = 0.0f;
            check(cudaEventRecord(ev_start));
            sweep64<<<blocks, 256>>>(d64, side, count);
            check(cudaMemcpy(h_gpu64.data(), d64, (size_t)count * sizeof(Result64), cudaMemcpyDeviceToHost));
            check(cudaEventRecord(ev_stop));
            check(cudaEventSynchronize(ev_stop));
            check(cudaEventElapsedTime(&ms, ev_start, ev_stop));
            gpu64_d2h_times.push_back((double)ms);
        }
        const double gpu64_d2h_ms = median_of(gpu64_d2h_times);

        // 4. GPU FP32 kernel-only: 1 warmup + median of 5 runs
        sweep32<<<blocks, 256>>>(d32, side, count);
        check(cudaGetLastError());
        check(cudaDeviceSynchronize());

        std::vector<double> gpu32_k_times;
        for (int r = 0; r < 5; ++r) {
            float ms = 0.0f;
            check(cudaEventRecord(ev_start));
            sweep32<<<blocks, 256>>>(d32, side, count);
            check(cudaEventRecord(ev_stop));
            check(cudaEventSynchronize(ev_stop));
            check(cudaEventElapsedTime(&ms, ev_start, ev_stop));
            gpu32_k_times.push_back((double)ms);
        }
        const double gpu32_k_ms = median_of(gpu32_k_times);
        check(cudaMemcpy(h_gpu32.data(), d32, (size_t)count * sizeof(Result32), cudaMemcpyDeviceToHost));

        // Verify accuracy and finiteness
        double max_diff_64 = 0.0, max_diff_32 = 0.0;
        for (int i = 0; i < count; ++i) {
            if (!std::isfinite(h_gpu64[i].required) || !std::isfinite(h_gpu32[i].required)) {
                fprintf(stderr, "Non-finite value at side=%d, idx=%d\n", side, i);
                return 3;
            }
            max_diff_64 = std::max(max_diff_64, std::fabs(h_cpu[i].required - h_gpu64[i].required));
            max_diff_32 = std::max(max_diff_32, std::fabs(h_cpu[i].required - (double)h_gpu32[i].required));
        }
        if (max_diff_64 > 1e-10) {
            fprintf(stderr, "FP64 mismatch too large: %g\n", max_diff_64);
            return 4;
        }

        printf("%-6d | %-9d | %10.3f | %12.3f | %12.3f | %12.3f | %11.2fx | %11.2fx | %10.2fx | %10.3e\n",
               side, count, cpu_ms, gpu64_k_ms, gpu64_d2h_ms, gpu32_k_ms,
               cpu_ms / gpu64_k_ms, cpu_ms / gpu64_d2h_ms, cpu_ms / gpu32_k_ms, max_diff_32);

        check(cudaFree(d64));
        check(cudaFree(d32));
    }

    check(cudaEventDestroy(ev_start));
    check(cudaEventDestroy(ev_stop));
    return 0;
}
