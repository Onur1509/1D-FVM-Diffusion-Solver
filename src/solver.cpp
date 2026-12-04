#include "solver.hpp"
#include <cmath>
#include <numbers>
#include <stdexcept>

DiffusionSolver1D::DiffusionSolver1D(std::size_t num_cells, double alpha, double dt, double dx)
    : num_cells_(num_cells), alpha_(alpha), dt_(dt), dx_(dx),
      u_(num_cells, 0.0), u_new_(num_cells, 0.0),
      fluxes_(num_cells + 1, 0.0) {
    if (num_cells < 2) {
        throw std::invalid_argument("num_cells muss >= 2 sein.");
    }
    if (alpha <= 0.0 || dt <= 0.0 || dx <= 0.0) {
        throw std::invalid_argument("Physikalische Parameter muessen strikt positiv sein.");
    }
    if ((alpha_ * dt_) / (dx_ * dx_) > 0.5) {
        throw std::invalid_argument("Stabilitätskriterium verletzt: alpha * dt / dx^2 > 0.5");
    }
}

void DiffusionSolver1D::set_initial_condition(const std::vector<double>& initial_condition) {
    if (initial_condition.size() != num_cells_) {
        throw std::invalid_argument("Größe der Anfangsbedingung passt nicht zur Zellenzahl.");
    }
    u_ = initial_condition;
    u_new_ = initial_condition;
}

void DiffusionSolver1D::set_boundary_conditions(double left_bc, double right_bc) {
    left_bc_ = left_bc;
    right_bc_ = right_bc;
}

void DiffusionSolver1D::step() {
    // 1. Randflüsse berechnen
    fluxes_[0] = -alpha_ * (u_[0] - left_bc_) / (0.5 * dx_);
    fluxes_[num_cells_] = -alpha_ * (right_bc_ - u_[num_cells_ - 1]) / (0.5 * dx_);

    // 2. Innere Flüsse berechnen (parallel nur wenn N >= 1000)
    #pragma omp parallel for schedule(static) if(num_cells_ >= 1000)
    for (std::size_t i = 1; i < num_cells_; ++i) {
        fluxes_[i] = -alpha_ * (u_[i] - u_[i - 1]) / dx_;
    }

    // 3. Zellupdate
    const double dtdx = dt_ / dx_;
    #pragma omp parallel for schedule(static) if(num_cells_ >= 1000)
    for (std::size_t i = 0; i < num_cells_; ++i) {
        u_new_[i] = u_[i] - dtdx * (fluxes_[i + 1] - fluxes_[i]);
    }

    u_.swap(u_new_);
    time_ += dt_;
}

Result solve(std::size_t n_cells, double alpha, double t_end, double cfl) {
    if (n_cells < 2) throw std::invalid_argument("n_cells muss >= 2 sein.");
    if (alpha <= 0.0) throw std::invalid_argument("alpha muss > 0 sein.");
    if (t_end <= 0.0) throw std::invalid_argument("t_end muss > 0 sein.");
    if (cfl <= 0.0 || cfl > 0.5) throw std::invalid_argument("cfl muss in (0, 0.5] liegen.");

    double dx = 1.0 / static_cast<double>(n_cells);
    double dt_max = cfl * (dx * dx) / alpha;

    std::size_t n_steps = static_cast<std::size_t>(std::ceil(t_end / dt_max));
    double dt = t_end / static_cast<double>(n_steps);

    Result res;
    res.x.resize(n_cells);
    std::vector<double> u0(n_cells);

    #pragma omp parallel for schedule(static) if(n_cells >= 1000)
    for (std::size_t i = 0; i < n_cells; ++i) {
        res.x[i] = (static_cast<double>(i) + 0.5) * dx;
        u0[i] = std::sin(std::numbers::pi * res.x[i]);
    }

    DiffusionSolver1D solver(n_cells, alpha, dt, dx);
    solver.set_initial_condition(u0);
    solver.set_boundary_conditions(0.0, 0.0);

    for (std::size_t step = 0; step < n_steps; ++step) {
        solver.step();
    }

    res.u = solver.get_solution();
    res.t_end = solver.get_time();
    res.n_steps = n_steps;

    return res;
}

double exact_solution(double x, double t, double alpha) {
    return std::exp(-alpha * std::numbers::pi * std::numbers::pi * t) * std::sin(std::numbers::pi * x);
}

double l2_error(const Result& res, double alpha) {
    double sum = 0.0;
    double dx = 1.0 / static_cast<double>(res.x.size());

    #pragma omp parallel for reduction(+:sum) schedule(static) if(res.x.size() >= 1000)
    for (std::size_t i = 0; i < res.x.size(); ++i) {
        double exact = exact_solution(res.x[i], res.t_end, alpha);
        double diff = res.u[i] - exact;
        sum += diff * diff;
    }
    return std::sqrt(dx * sum);
}
