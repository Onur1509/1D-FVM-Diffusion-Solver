#include "solver.hpp"
#include <iostream>
#include <fstream>

int main(int argc, char* argv[]) {
    std::size_t n_cells = 40;
    double alpha = 0.1;
    double t_end = 0.5;
    double cfl = 0.4;
    std::string filename = "solution.csv";
    
    if (argc >= 4) {
        n_cells = std::stoul(argv[1]);
        alpha = std::stod(argv[2]);
        t_end = std::stod(argv[3]);
    }
    if (argc >= 5) {
        filename = argv[4];
    }

    std::cout << "--- 1D Finite-Volumen Wärmeleitungslöser ---" << std::endl;
    std::cout << "Zellen: " << n_cells << ", alpha: " << alpha << ", t_end: " << t_end << std::endl;

    Result res = solve(n_cells, alpha, t_end, cfl);
    double err = l2_error(res, alpha);

    std::cout << "Berechnung abgeschlossen in " << res.n_steps << " Zeitschritten." << std::endl;
    std::cout << "L2-Fehler: " << err << std::endl;

    std::ofstream out(filename);
    out << "x,u_numerisch,u_exakt\n";
    for (std::size_t i = 0; i < res.x.size(); ++i) {
        out << res.x[i] << "," << res.u[i] << "," << exact_solution(res.x[i], res.t_end, alpha) << "\n";
    }
    std::cout << "Ergebnisse gespeichert in " << filename << std::endl;

    return 0;
}
