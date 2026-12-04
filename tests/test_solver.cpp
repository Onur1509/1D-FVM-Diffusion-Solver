#include <catch2/catch_test_macros.hpp>
#include <catch2/matchers/catch_matchers_floating_point.hpp>
#include "solver.hpp"
#include <cmath>

TEST_CASE("Eingabepruefung", "[solver]") {
    REQUIRE_THROWS_AS(solve(1, 0.1, 0.5, 0.4), std::invalid_argument);
    REQUIRE_THROWS_AS(solve(40, -0.1, 0.5, 0.4), std::invalid_argument);
    REQUIRE_THROWS_AS(solve(40, 0.1, -0.5, 0.4), std::invalid_argument);
    REQUIRE_THROWS_AS(solve(40, 0.1, 0.5, 0.6), std::invalid_argument);
}

TEST_CASE("Klassen-Validierung & Stabilitaet", "[solver]") {
    // Ungueltige Zellzahl
    REQUIRE_THROWS_AS(DiffusionSolver1D(1, 0.1, 0.001, 0.1), std::invalid_argument);
    // Stabilitätsverletzung: alpha * dt / dx^2 > 0.5 (hier 1.0 * 0.1 / 0.01 = 10 > 0.5)
    REQUIRE_THROWS_AS(DiffusionSolver1D(10, 1.0, 0.1, 0.1), std::invalid_argument);
    // Ungueltige Vektorgroesse
    DiffusionSolver1D solver(10, 0.1, 0.001, 0.1);
    REQUIRE_THROWS_AS(solver.set_initial_condition({1.0, 2.0}), std::invalid_argument);
}

TEST_CASE("Beschraenktheit der Loesung", "[solver]") {
    Result res = solve(40, 0.1, 0.5, 0.4);
    for (double val : res.u) {
        REQUIRE(val >= 0.0);
        REQUIRE(val <= 1.0);
    }
}

TEST_CASE("Fehlerschranke fuer N=80", "[solver]") {
    Result res = solve(80, 0.1, 0.5, 0.4);
    double err = l2_error(res, 0.1);
    REQUIRE(err < 1e-4);
}

TEST_CASE("Konvergenztest 2. Ordnung", "[solver]") {
    std::vector<std::size_t> grid_sizes = {20, 40, 80, 160};
    std::vector<double> errors;
    double alpha = 0.1;
    double t_end = 0.5;
    double cfl = 0.4;

    for (auto n : grid_sizes) {
        Result res = solve(n, alpha, t_end, cfl);
        errors.push_back(l2_error(res, alpha));
    }

    for (std::size_t i = 1; i < errors.size(); ++i) {
        REQUIRE(errors[i] < errors[i - 1]);
        double order = std::log(errors[i - 1] / errors[i]) / std::log(2.0);
        REQUIRE_THAT(order, Catch::Matchers::WithinAbs(2.0, 0.15));
    }
}
