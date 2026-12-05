# 1D Finite-Volume Diffusion Solver & Verification Pipeline

[![CI](https://github.com/Onur1509/1D-FVM-Diffusion-Solver/actions/workflows/ci.yml/badge.svg)](https://github.com/Onur1509/1D-FVM-Diffusion-Solver/actions/workflows/ci.yml)

Ein modulares, zweisprachiges Simulations- und HPC-Projekt für die instationäre 1D-Wärmeleitungsgleichung (Diffusionsgleichung):
1. **C++20 Solver (OpenMP):** Finite-Volumen-Verfahren (FVM) 2. Ordnung mit Zellmitten-Diskretisierung, Zero-Allocation Memory Tuning, Konditionierung (`if(N>=1000)`) und Catch2-Tests.
2. **Python Postprocessing (`heat_postprocess`):** Datenvalidierung der Simulationsschnittstelle (17 Stellen Präzision), Fehleranalyse und automatisierte Plot-Erstellung.
3. **Performance & Skalierung:** Strong-Scaling-Benchmark, Speedup-/Effizienzanalyse und Profiling-Dokumentation ([`docs/profiling.md`](docs/profiling.md)).
4. **Continuous Integration (CI):** Automatisierte GitHub Actions Pipeline mit getrennten C++- und Python-Jobs (Matrix 3.10–3.12).

---

## Mathematisches Problem & Diskretisierung

Gelöst wird das Anfangs-Randwertproblem:
$$\frac{\partial u}{\partial t} = \alpha \frac{\partial^2 u}{\partial x^2}, \quad x \in [0, 1], \quad u(0, t) = u(1, t) = 0, \quad u(x, 0) = \sin(\pi x)$$

Die exakte analytische Referenzlösung lautet:
$$u_{\text{exakt}}(x, t) = \exp(-\alpha \pi^2 t) \sin(\pi x)$$

* **Raumdiskretisierung:** Finite-Volumen-Verfahren 2. Ordnung mit zentralen Differenzen auf äquidistantem Gitter. An den Rändern wird der Abstand $\Delta x / 2$ zwischen Zellmitte und Randfläche exakt berücksichtigt.
* **Zeitdiskretisierung:** Explizites Euler-Verfahren mit automatischer Zeitschrittanpassung unter Einhaltung des Stabilitätskriteriums:
  $$\frac{\alpha \Delta t}{\Delta x^2} \le 0{,}5$$

---

## Verifikation & Konvergenzanalyse

Für $\alpha = 0{,}1$ und $t_{\text{end}} = 0{,}5$ bei $\text{CFL} = 0{,}4$:

| Gitterzellen ($N$) | Zeitschritte | $L_2$-Fehler | Beobachtete Ordnung ($p$) |
|:------------------:|:------------:|:------------:|:-------------------------:|
| 20                 | 50           | $6{,}16 \times 10^{-4}$ | —                         |
| 40                 | 200          | $1{,}53 \times 10^{-4}$ | $\approx 2{,}01$          |
| 80                 | 800          | $3{,}83 \times 10^{-5}$ | $\approx 2{,}00$          |
| 160                | 3200         | $9{,}58 \times 10^{-6}$ | $\approx 2{,}00$          |

Die theoretische räumliche Konvergenzordnung von $2{,}0$ wird exakt reproduzierbar bestätigt.

---

## High-Performance-Computing & Profiling (OpenMP)

### 1. Memory-Tuning & Profiling
Der Solver allokiert im Zeitschritt **0 Bytes dynamischen Speicher**. Details und Ursachenanalyse sind in [`docs/profiling.md`](docs/profiling.md) dokumentiert.

### 2. Strong-Scaling-Messung ($N = 200\,000$, 500 Zeitschritte)
Gemessen auf einer Intel(R) Core(TM) Ultra 7 258V (4 P-Cores + 4 LP E-Cores):

| Threads | Rechenzeit (ms) | Speedup $S(p)$ | Parallele Effizienz $E(p)$ | Durchsatz (MCUPS) |
|:-------:|:---------------:|:--------------:|:--------------------------:|:-----------------:|
| 1       | 275.0           | 1.00x          | 100.0%                     | 363.6             |
| 2       | 162.0           | 1.70x          | 84.9%                      | 617.3             |
| 4       | 181.2           | 1.52x          | 38.0%                      | 552.0             |
| 8       | 716.6           | 0.38x          | 4.8%                       | 139.5             |

**Analyse:**
* Bis zu 2 Threads skaliert der Solver sehr effizient ($1{,}70\times$).
* Ab 4 Threads limitiert die Hauptspeicherbandbreite (**Memory-Bandwidth-Bound**), da das 1D-Verfahren eine geringe Rechenintensität aufweist.
* Bei 8 Threads führt die Kombination aus Hyperthreading-Ressourcenteilung und OpenMP-Synchronisationsbarrieren zu einem deutlichen Performance-Einbruch.

---

## Qualitätssicherung & CI/CD Pipeline

* **Multi-Stage CI:** Getrennte GitHub Actions Jobs für C++ (Build & CTest) und Python (Ruff, Pytest, Matrix 3.10–3.12).
* **Mutationstests:** Die Sensitivität der Tests gegenüber physikalischen Fehlern wurde verifiziert (falscher Randabstand $\Delta x$ statt $\Delta x/2$ führt zum Abbruch der Konvergenzordnung). Der abgewiesene Testlauf ist dokumentiert in [Pull Request #1](https://github.com/Onur1509/1D-FVM-Diffusion-Solver/pull/1).

---

## Bauen, Testen und Ausführen

### 1. C++ Solver
```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build
ctest --test-dir build --output-on-failure
```
### 2. Python Postprocessing & Pytest
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e python/
pip install pytest ruff

ruff check python/ scripts/
pytest python/tests
```
### 3. Simulation & Scaling Benchmark
```bash
./build/heat1d 40 0.1 0.5 solution.csv
python -m heat_postprocess.cli solution.csv --plot solution_comparison.png
python python/benchmark_scaling.py
```

## Werkzeuge & Transparenz
- **C++20/OpenMP/CMake:** Numerischer Löser mit Zero-Allocation Tuning
- **Python/NumPy/Matplotlib:** Datenvalidierung mit 17 signifikaten Dezimalstellen
- **Qualitätssicherung:** Catch2 v3, Pytest, Ruff Linter, GitHub Actions CI
- **KI-Agenten & Orchestrierung:** Kontextrichtlinien über CLAUDE.md, Copilot Instructions und Diagnose-Tool in scripts/ci_agent_diagnose.py (Dokumentation in docs/agent_workflow.md)

