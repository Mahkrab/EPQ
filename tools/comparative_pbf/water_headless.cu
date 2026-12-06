// Runs upstream water-sim2 kernels without OpenGL; output copies are outside timing.
#include "kernel.cu"
#include <chrono>
#include <fstream>

int main(int argc, char **argv) {
    if (argc != 7) return 2;
    int nx = atoi(argv[1]), ny = atoi(argv[2]), nz = atoi(argv[3]);
    bool matched = std::string(argv[4]) == "matched";
    std::string out = argv[5];
    int steps = atoi(argv[6]);
    float spacing = 0.8f / nx, dt = matched ? 1.f / 240 : 1.f / 120;

    g_initial_positions.clear();
    for (int x = 0; x < nx; x++)
        for (int y = 0; y < ny; y++)
            for (int z = 0; z < nz; z++)
                g_initial_positions.push_back(make_float3(
                    .08f + x * spacing, .04f + y * spacing, .08f + z * spacing));
    g_particle_count = g_initial_positions.size();
    upload_params();
    g_params.box_min = make_float3(0, 0, 0);
    g_params.box_max = make_float3(2.4, 1.8, 1.0);
    g_params.particle_radius = spacing / 2;
    g_params.kernel_radius = spacing * 1.7f;
    // Use upstream calibration on the actual benchmark lattice and support radius.
    g_params.rest_density = estimate_rest_density(g_params.kernel_radius) * .95f;
    g_params.gravity = -9.81f;
    if (matched) {
        g_params.solver_iterations = 8;
        g_params.kernel_radius = spacing * 2;
        g_params.rest_density = estimate_rest_density(g_params.kernel_radius) * .95f;
        g_params.viscosity_c = 0;
        g_params.vorticity_eps = 0;
    }
    compute_grid_dims(g_params);
    CUDA_CHECK(cudaMemcpyToSymbol(c_params, &g_params, sizeof(g_params)));
    allocate_simulation_buffers();
    reset_simulation();
    g_initialized = true;

    float4 *render;
    CUDA_CHECK(cudaMalloc(&render, g_particle_count * sizeof(float4)));
    MouseState mouse{};
    for (int i = 0; i < 20; i++) step_simulation(dt, mouse, render);
    CUDA_CHECK(cudaDeviceSynchronize());
    reset_simulation();
    CUDA_CHECK(cudaDeviceSynchronize());

    std::vector<float3> host(g_particle_count);
    std::ofstream frames;
    if (out != "-") frames.open(out, std::ios::binary);
    auto dump = [&]() {
        CUDA_CHECK(cudaMemcpy(host.data(), g_pos, host.size() * sizeof(float3),
                              cudaMemcpyDeviceToHost));
        frames.write((char *)host.data(), host.size() * sizeof(float3));
    };
    if (frames.is_open()) dump();

    double elapsed = 0;
    int stride = matched ? 4 : 2;
    for (int i = 1; i <= steps; i++) {
        auto start = std::chrono::steady_clock::now();
        step_simulation(dt, mouse, render);
        CUDA_CHECK(cudaDeviceSynchronize());
        elapsed += std::chrono::duration<double>(
            std::chrono::steady_clock::now() - start).count();
        if (frames.is_open() && i % stride == 0) dump();
    }
    printf("{\"particles\":%d,\"steps\":%d,\"dt\":%.10g,\"iterations\":%d,"
           "\"solver_wall_s\":%.9g,\"simulated_s\":%.9g}\n",
           g_particle_count, steps, dt, g_params.solver_iterations, elapsed, steps * dt);
    CUDA_CHECK(cudaFree(render));
    shutdown_simulation();
}
