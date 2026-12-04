#include "solver.hpp"
#include <fstream>
#include <iomanip>
#include <iostream>
#include <string>

int main(int argc, char* argv[]) {
    std::size_t n_cells = 40;
    double alpha = 0.1;
    double t_end = 0.5;
    double cfl = 0.4;
    std::string filename = "solution.csv";

    try {
        if (argc >= 2) n_cells = std::stoul(argv[1]);
        if (argc >= 3) alpha = std::stod(argv[2]);
        if (argc >= 4) t_end = std::stod(argv[3]);
        if (argc >= 5) filename = argv[4];

        std::cout << "--- 1D Finite-Volumen Wärmeleitungslöser ---\n";
        std::cout << "Zellen: " << n_cells << ", alpha: " << alpha << ", t_end: " << t_end << "\n";

        Result res = solve(n_cells, alpha, t_end, cfl);
        double err = l2_error(res, alpha);

        std::cout << "Berechnung abgeschlossen in " << res.n_steps << " Zeitschritten.\n";
        std::cout << std::setprecision(10) << "L2-Fehler (C++): " << err << "\n";

        std::ofstream out(filename);
        if (!out.is_open()) {
            std::cerr << "Fehler: Konnte Datei nicht öffnen: " << filename << "\n";
            return 1;
        }

        // Volle IEEE 754 doppelte Genauigkeit (17 Dezimalstellen)
        out << std::setprecision(17);
        out << "x,u_numerisch,u_exakt\n";
        for (std::size_t i = 0; i < res.x.size(); ++i) {
            out << res.x[i] << "," << res.u[i] << "," << exact_solution(res.x[i], res.t_end, alpha) << "\n";
        }
        std::cout << "Ergebnisse gespeichert in " << filename << "\n";

    } catch (const std::exception& e) {
        std::cerr << "Fehler: " << e.what() << "\n";
        return 1;
    }

    return 0;
}
