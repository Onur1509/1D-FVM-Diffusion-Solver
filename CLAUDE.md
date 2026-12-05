# 1D FVM Diffusion Solver - Agent Guidelines & Context

Dieses Repository enthält einen gekoppelten C++20/Python Simulations- und Verifikationscode für die 1D-Wärmeleitungsgleichung mit OpenMP-Parallelisierung und automatisierter Continuous Integration.

---

## 1. Build & Test Kommandos

Bevor Code committet oder als funktionierend gemeldet wird, MÜSSEN folgende Befehle fehlerfrei durchlaufen:

### C++ Build & Tests
```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --config Release
ctest --test-dir build --output-on-failure
```

### Python Linting, Unit- & Integrationstests
```bash
ruff check python/ scripts/
pytest python/tests
```

### Performance & Skalierung
```bash
./build/benchmark 100000 200
python python/benchmark_scaling.py
```

## 2. Architektur & Numerische Richtlinien
1. **Zero-Allocation im Zeitschritt:**
In DiffusionSolver1D::step() dürfen keine dynamischen Allokationen (std::vector, malloc, new) stattfinden.
2. **Erhaltung der Konvergenzordnung 2. Ordnung($\mathcal{O}{\Delta x^2}$):**
- Randabstand $\frac{\Delta x}{2} zwischen Zellmitte und Randfläche exakt berücksichtigen.
- Stabilitätsbedingung: $\frac{\alpha \Delta t}{\Delta x^2} \leq 0,5$
3. **OpenMP Multithreading:**
- Schleifen nur parallelisieren, wenn $\mathrm{N} \req 1000$
- Reduktion bei Fehlernormen (#pragma omp parallel for reduction(+:sum))
4. **Datenschnittstellen-Integrität:**
- CSV-Header: x,u_numerisch,u_exakt mit 17 signifikanten Dezimalstellen