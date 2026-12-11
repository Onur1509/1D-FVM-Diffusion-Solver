# 1D Finite-Volume Diffusion Solver & Verification Pipeline

[![CI](https://github.com/Onur1509/1D-FVM-Diffusion-Solver/actions/workflows/ci.yml/badge.svg)](https://github.com/Onur1509/1D-FVM-Diffusion-Solver/actions/workflows/ci.yml)

Kleines, getestetes Simulationsprojekt für die instationäre 1D-Wärmeleitungsgleichung. Schwerpunkte sind numerische Verifikation, Continuous Integration und die Analyse der OpenMP-Skalierung.

| Baustein | Inhalt |
|---|---|
| **C++20-Solver** | Finite-Volumen-Verfahren, explizites Euler-Verfahren, OpenMP, Catch2-Tests |
| **Python-Paket** `heat_postprocess` | CSV-Import mit Validierung, $L_2$-Fehler, Vergleichsplot; pytest und ruff |
| **CI** | GitHub Actions: C++-Job (Build, CTest) und Python-Job (Matrix 3.10 bis 3.12) |
| **Performance** | Strong-Scaling-Benchmark, Analyse in [`docs/profiling.md`](docs/profiling.md) |

## Inhalt

1. [Mathematisches Problem](#mathematisches-problem)
2. [Verifikation und Konvergenz](#verifikation-und-konvergenz)
3. [Performance und OpenMP-Skalierung](#performance-und-openmp-skalierung)
4. [Qualitätssicherung und CI](#qualitätssicherung-und-ci)
5. [Projektstruktur](#projektstruktur)
6. [Bauen, Testen, Ausführen](#bauen-testen-ausführen)
7. [Werkzeuge und Transparenz](#werkzeuge-und-transparenz)
8. [Grenzen](#grenzen)

## Mathematisches Problem

Gelöst wird das Anfangs-Randwertproblem

$$
\frac{\partial u}{\partial t} = \alpha \frac{\partial^2 u}{\partial x^2}, \qquad x \in [0, 1], \qquad u(0, t) = u(1, t) = 0, \qquad u(x, 0) = \sin(\pi x)
$$

mit der analytischen Referenzlösung

$$
u_{\text{exakt}}(x, t) = \exp(-\alpha \pi^2 t)\, \sin(\pi x).
$$

- **Raumdiskretisierung:** zellzentriertes Finite-Volumen-Verfahren auf einem äquidistanten Gitter. Die Flüsse an den Zellflächen werden mit zentralen Differenzen berechnet. An den Dirichlet-Rändern beträgt der Abstand zwischen Zellmitte und Rand $\Delta x / 2$.
- **Zeitdiskretisierung:** explizites Euler-Verfahren. Der Zeitschritt folgt aus der CFL-Zahl (Standard 0,4) und wird so angepasst, dass die Endzeit exakt erreicht wird. Stabilitätsgrenze:

$$
\frac{\alpha \, \Delta t}{\Delta x^2} \le 0{,}5
$$

Die schrittweise Herleitung steht in [`docs/herleitung.md`](docs/herleitung.md).

## Verifikation und Konvergenz

Parameter: $\alpha = 0{,}1$, $t_{\text{end}} = 0{,}5$, $\text{CFL} = 0{,}4$.

| Zellen $N$ | Zeitschritte | $L_2$-Fehler | Beobachtete Ordnung $p$ |
|:---:|:---:|:---:|:---:|
| 20  | 50   | $6{,}16 \times 10^{-4}$ | — |
| 40  | 200  | $1{,}53 \times 10^{-4}$ | $\approx 2{,}00$ |
| 80  | 800  | $3{,}83 \times 10^{-5}$ | $\approx 2{,}00$ |
| 160 | 3200 | $9{,}58 \times 10^{-6}$ | $\approx 2{,}00$ |

Die Ordnung gilt für den **Gesamtfehler** bei festem CFL. Wegen $\Delta t \propto \Delta x^2$ sinken Raum- und Zeitfehler gemeinsam mit $\Delta x^2$, sie werden hier nicht getrennt ausgewiesen.

Reproduktion:

```bash
for n in 20 40 80 160; do ./build/heat1d $n 0.1 0.5 out.csv; done
```

## Performance und OpenMP-Skalierung

Strong Scaling mit $N = 200\,000$ Zellen und 500 Zeitschritten, gemessen mit `python python/benchmark_scaling.py` auf einem Intel Core Ultra 7 258V (4 P-Kerne + 4 LP-E-Kerne, 8 Threads, kein Hyper-Threading).

<!-- TODO: Betriebssystem, Compiler, Energieprofil und Anzahl der Wiederholungen (Median) ergänzen. -->

| Threads | Rechenzeit (ms) | Speedup $S(p)$ | Effizienz $E(p)$ | Durchsatz (MCUPS) |
|:---:|:---:|:---:|:---:|:---:|
| 1 | 275,0 | 1,00 | 100,0 % | 363,6 |
| 2 | 162,0 | 1,70 | 84,9 % | 617,3 |
| 4 | 181,2 | 1,52 | 38,0 % | 552,0 |
| 8 | 716,6 | 0,38 | 4,8 % | 139,5 |

$S(p) = T(1)/T(p)$, $E(p) = S(p)/p$, MCUPS = Millionen Zellupdates pro Sekunde.

**Was die Messung zeigt**

- Bis 2 Threads skaliert der Solver gut (Speedup 1,70).
- Mit 4 Threads ist er langsamer als mit 2, mit 8 Threads sogar langsamer als mit 1.

**Mögliche Ursachen** (Hypothesen, noch nicht einzeln überprüft): ungleich schnelle Kerne bei statischer Lastverteilung, Cache- oder Speicherbandbreite, Synchronisationsaufwand durch zwei parallele Regionen pro Zeitschritt und Leistungs- oder Temperaturgrenzen im Laptop. Prüfplan und Details stehen in [`docs/profiling.md`](docs/profiling.md).

Weitere Maßnahmen: Im Zeitschritt werden keine Arbeitsvektoren allokiert, und die OpenMP-Schleifen laufen nur ab $N \ge 1000$ parallel (`if`-Klausel), damit kleine Gitter keinen Thread-Overhead zahlen.

Die CI führt den Benchmark nur als Funktionstest aus. Die Zahlen oben stammen von einem lokalen Rechner, nicht von den geteilten GitHub-Runnern.

## Qualitätssicherung und CI

**C++-Tests (Catch2 v3.5.2, 5 Testfälle):** Eingabeprüfung, Klassen-Validierung und Stabilität, Beschränktheit der Lösung, Fehlerschranke für $N = 80$, Konvergenztest 2. Ordnung.

**Python-Tests (pytest, 8 Tests):** End-to-End-Pipeline (C++-Programm → CSV → Python), Laufzeit-Smoke-Test (Schranke 1,5 s, fängt nur grobe Fehler), $L_2$-Fehler (identische Daten, bekannter Wert, Längenfehler), CSV-Import (gültig, fehlende Spalten, NaN).

**CI (GitHub Actions)**

1. `cpp-job`: konfigurieren, bauen, `ctest`, Binaries als Artefakt hochladen.
2. `python-job` (Matrix 3.10, 3.11, 3.12): Binaries laden, `ruff check python/`, `pytest`. Nur unter Python 3.12 läuft zusätzlich Beispiel-Simulation, Plot und Skalierungsbenchmark.

**Mutationstest:** Ein falscher Randabstand ($\Delta x$ statt $\Delta x / 2$) lässt den Konvergenztest fehlschlagen. Der abgewiesene Lauf ist in [Pull Request #1](https://github.com/Onur1509/1D-FVM-Diffusion-Solver/pull/1) dokumentiert.

## Projektstruktur

```text
.
├── CMakeLists.txt
├── CLAUDE.md                     Kontext und Regeln für Coding-Agenten
├── include/solver.hpp
├── src/                          solver.cpp, main.cpp, benchmark.cpp
├── tests/test_solver.cpp         Catch2-Tests
├── python/
│   ├── heat_postprocess/         CSV-Import, Metriken, CLI
│   ├── tests/                    pytest
│   ├── benchmark_scaling.py
│   └── pyproject.toml
├── scripts/ci_agent_diagnose.py  Fehlerauszug und Agent-Prompt
├── docs/                         herleitung.md, profiling.md, agent_workflow.md
└── .github/                      workflows/ci.yml, copilot-instructions.md
```

## Bauen, Testen, Ausführen

Voraussetzungen: CMake ≥ 3.16, C++20-Compiler mit OpenMP, Python ≥ 3.10.

```bash
# C++: bauen und testen
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build
ctest --test-dir build --output-on-failure

# Python: Umgebung, Linting, Tests
python3 -m venv .venv
source .venv/bin/activate
pip install -e python/
pip install pytest ruff
ruff check python/ scripts/
pytest python/tests

# Simulation, Auswertung, Benchmark
./build/heat1d 40 0.1 0.5 solution.csv
python -m heat_postprocess.cli solution.csv --plot solution_comparison.png
python python/benchmark_scaling.py
```

Aufruf des Programms: `heat1d <Zellen> <alpha> <t_end> <ausgabe.csv>`.

## Werkzeuge und Transparenz

- **Numerik und Build:** C++20, OpenMP, CMake, Catch2
- **Auswertung:** Python, NumPy, Matplotlib
- **Qualitätssicherung:** pytest, ruff, GitHub Actions
- **KI-Unterstützung:** Claude, ChatGPT und GitHub Copilot dienten als Sparringspartner, etwa für CI-Konfiguration, Testfälle und Code-Reviews. Der Code wurde vor dem Übernehmen geprüft.
- **Agenten-Kontext:** `CLAUDE.md`, `.github/copilot-instructions.md` und ein Diagnose-Skript, das Testfehler als Prompt aufbereitet (siehe [`docs/agent_workflow.md`](docs/agent_workflow.md)).

<!-- TODO: Bitte prüfen, ob die Beschreibung der KI-Nutzung genau stimmt (was selbst geschrieben, was mit KI-Hilfe entstanden ist). -->

## Grenzen

- Nur 1D, äquidistantes Gitter, Dirichlet-Ränder, explizites Zeitverfahren (CFL ≤ 0,5).
- OpenMP ist Pflicht (`find_package(OpenMP REQUIRED)`). Unter macOS mit Apple-Clang wird dafür `libomp` benötigt.
- Die Skalierungsmessung stammt von einem einzelnen Laptop und ist nicht auf andere Systeme übertragbar.
