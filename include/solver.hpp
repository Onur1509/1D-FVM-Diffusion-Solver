#pragma once

#include <cstddef>
#include <vector>

struct Result {
    std::vector<double> x;
    std::vector<double> u;
    double t_end{0.0};
    std::size_t n_steps{0};
};

Result solve(std::size_t n_cells, double alpha, double t_end, double cfl);
double exact_solution(double x, double t, double alpha);
double l2_error(const Result& res, double alpha);

class DiffusionSolver1D {
public:
    DiffusionSolver1D(std::size_t num_cells, double alpha, double dt, double dx);

    void set_initial_condition(const std::vector<double>& initial_condition);
    void set_boundary_conditions(double left_bc, double right_bc);
    void step();

    const std::vector<double>& get_solution() const noexcept { return u_; }
    double get_time() const noexcept { return time_; }

private:
    std::size_t num_cells_;
    double alpha_;
    double dt_;
    double dx_;
    double time_{0.0};

    double left_bc_{0.0};
    double right_bc_{0.0};

    std::vector<double> u_;
    std::vector<double> u_new_;
    std::vector<double> fluxes_;
};
