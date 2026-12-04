# 1D FVM Diffusion Solver - Agent Guidelines & Context

Dieses Repository enthält einen gekoppelten C++20/Python Simulations- und Verifikationscode für die 1D-Wärmeleitungsgleichung mit OpenMP-Parallelisierung und automatisierter Continuous Integration.

---

## 1. Build & Test Kommandos (Non-Negotiable)

Bevor Code committet oder als funktionierend gemeldet wird, MÜSSEN alle folgenden Befehle erfolgreich durchlaufen:

### C++ Build & Catch2 Tests
```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --config Release
ctest --test-dir build --output-on-failure
```

### Python Linting, Unit- & Integrationstests
```bash
ruff check python/
pytest python/tests
```

### Performance & Skalierung
```bash
.build/benchmark 100000 200
python/python/benchmark_scaling.py
```

## 2. Architektur & numerische Richtlinien

Jeder Coding-Agent muss sich strikt an folgende Programmier- und Physikregeln halten:

1. Zero-Allocation im Zeitschritt:
- In DiffusionSolver1D::step() dürfen keine dynamischen Allokationen (std::vector, malloc, new) stattfinden. Alle Vektoren/Puffer (fluxes_, u_new_) müssen im Konstruktor vorallokiert sein.
2. Erhaltung der Konvergenzordnung 2.Ordnung $(\mathcal{O}(\Delta x^2))$:
- Die Randflussberechnung muss immer den Abstand $\frac{\Delta x}{2}$ zwischen Zellmitte und Randfläche berücksichtigen. Ein falscher Abstand führt zum Einbruch der EOC auf 1. Ordnung!
- Stabilitätsbedingung: $ \frac{\alpha \Delta t}{\Delta x^2} \leq 0,5 $
3. OpenMP Multithreading:
- Schleifen über Zellflüsse und Updates müssen thread-safe sein (keine False Sharing, keine Race Conditions an den Rändern)
- Reduktionen bei Summen (#pragma omp parallel for reduction(+:sum))
4. Datenschnittstellen-Integrität:
- CSV-Header müssen zwingend x,u_numerisch,u_exakt enthalten
- Keine Werte wie NaN oder Inf ausgeben

## 3. Rollenmodell für KI-Agenten (Orchestrierung)
Bei komplexen Aufgaben agieren Agenten in drei definierten Sub-Rollen:
1. developer (Entwickler): Implementiert Kernfeatures in C++ oder Python, achtet auf Performance und strikte Typisierung.
2. qa-tester (Test-Ingenieur): Schreibt Catch2- und Pytest-Tests gegen Grenzfälle, Stabilität und numerische Regressionen.
3. ci-reviewer (Reviewer): Analysiert CI-Logs, sucht nach Compiler-Warnungen (-Wall -Wextra -Wpedantic) und prüft, ob die Konvergenzordnung eingehalten wird.