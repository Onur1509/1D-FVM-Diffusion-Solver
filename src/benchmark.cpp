#include "solver.hpp"
#include <chrono>
#include <iostream>
#include <omp.h>
#include <string>

int main(int argc, char* argv[]) {
    // Standardparameter für einen messbaren Benchmark
    std::size_t n_cells = 200000;
    std::size_t n_steps = 1000;
    double alpha = 0.1;
    double dx = 1.0 / static_cast<double>(n_cells);
    double dt = 0.4 * (dx * dx) / alpha; // CFL = 0.4

    if (argc >= 2) {
        n_cells = std::stoul(argv[1]);
        dx = 1.0 / static_cast<double>(n_cells);
        dt = 0.4 * (dx * dx) / alpha;
    }
    if (argc >= 3) {
        n_steps = std::stoul(argv[2]);
    }

    DiffusionSolver1D solver(n_cells, alpha, dt, dx);
    std::vector<double> u0(n_cells, 1.0);
    solver.set_initial_condition(u0);
    solver.set_boundary_conditions(0.0, 0.0);

    // Warm-up Schritt (Cache füllen & Thread-Pool starten)
    solver.step();

    // Zeitmessung starten
    auto start = std::chrono::high_resolution_clock::now();

    for (std::size_t s = 0; s < n_steps; ++s) {
        solver.step();
    }

    auto end = std::chrono::high_resolution_clock::now();
    std::chrono::duration<double, std::milli> duration_ms = end - start;

    int threads = omp_get_max_threads();
    double mcups = (static_cast<double>(n_cells) * n_steps) / (duration_ms.count() * 1000.0); // Mega Cell Updates / s

    // Maschinenlesbare Ausgabe im CSV-Format: threads,n_cells,n_steps,duration_ms,mcups
    std::cout << threads << "," << n_cells << "," << n_steps << ","
              << duration_ms.count() << "," << mcups << std::endl;

    return 0;
}
