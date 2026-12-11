# 1D FVM Diffusion Solver: Kontext und Regeln für Coding-Agenten

Gekoppeltes C++20/Python-Projekt für die 1D-Wärmeleitungsgleichung mit OpenMP und Continuous Integration. Details: [`README.md`](README.md), [`docs/herleitung.md`](docs/herleitung.md), [`docs/profiling.md`](docs/profiling.md).

## 1. Befehle

Vor jeder Meldung „fertig" müssen diese Befehle fehlerfrei durchlaufen.

```bash
# C++: bauen und testen
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build
ctest --test-dir build --output-on-failure

# Python: Linting und Tests (benötigt die gebauten Binaries in build/)
ruff check python/ scripts/
pytest python/tests

# Performance (nur bei Änderungen am Solver)
./build/benchmark 100000 200
python python/benchmark_scaling.py
```

## 2. Numerische Invarianten

1. **Keine Allokationen im Zeitschritt.** In `DiffusionSolver1D::step()` sind `std::vector`-Neuanlagen, `malloc` und `new` verboten. Arbeitsvektoren sind Member.
2. **Randbehandlung.** Zwischen Zellmitte und Dirichlet-Rand gilt der Abstand $\Delta x / 2$. Ein falscher Abstand zerstört die zweite Ordnung.
3. **Stabilität.** Es muss $\alpha \, \Delta t / \Delta x^2 \le 0{,}5$ gelten. Der Konstruktor prüft das.
4. **Konvergenzordnung.** Der Konvergenztest erwartet $p \approx 2$ (Toleranz im Test). Die Toleranz nicht lockern, um einen Test grün zu machen.
5. **OpenMP.** Schleifen laufen nur ab $N \ge 1000$ parallel (`if`-Klausel). Fehlernormen nutzen `reduction(+:sum)`.
6. **CSV-Schnittstelle.** Header `x,u_numerisch,u_exakt`, Werte mit 17 signifikanten Stellen. Die Python-Auswertung hängt daran.

## 3. Dateiübersicht

| Pfad | Inhalt |
|---|---|
| `include/solver.hpp`, `src/solver.cpp` | Solver, `exact_solution`, `l2_error` |
| `src/main.cpp`, `src/benchmark.cpp` | Kommandozeilenprogramm und Benchmark |
| `tests/test_solver.cpp` | Catch2-Tests |
| `python/heat_postprocess/` | CSV-Import, Metriken, CLI |
| `python/tests/` | pytest (Unit, Integration, Smoke) |
| `scripts/ci_agent_diagnose.py` | Fehlerauszug und Prompt-Generator |

## 4. Arbeitsregeln

- Kleine, überprüfbare Änderungen. Ein Thema pro Änderung.
- Tests nicht abschwächen oder löschen, um einen Fehler zu verdecken. Bei einem Fehlschlag die Ursache im Code suchen.
- Keine Messwerte oder Kennzahlen erfinden. Zahlen in Dokumenten müssen aus einem reproduzierbaren Lauf stammen.
- Nach Änderungen immer beide Testsuiten (CTest und pytest) ausführen.
- Dokumentation anpassen, wenn sich Verhalten, Befehle oder Zahlen ändern.
