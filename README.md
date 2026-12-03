# 1D Finite-Volume Diffusion Solver

[![CI](https://github.com/Onur1509/1D-FVM-Diffusion-Solver/actions/workflows/ci.yml/badge.svg)](https://github.com/Onur1509/1D-FVM-Diffusion-Solver/actions/workflows/ci.yml)

Ein modularer C++20 Löser für die instationäre 1D-Wärmeleitungsgleichung (Diffusionsgleichung) basierend auf der Finite-Volumen-Methode (FVM) mit Zellmitten-Diskretisierung, expliziter Zeitschrittsteuerung und automatisierter Continuous Integration (CI).

## Mathematisches Problem & Diskretisierung

Gelöst wird das Anfangs-Randwertproblem:
$$\frac{\partial u}{\partial t} = \alpha \frac{\partial^2 u}{\partial x^2}, \quad x \in [0, 1], \quad u(0, t) = u(1, t) = 0, \quad u(x, 0) = \sin(\pi x)$$

Die exakte analytische Referenzlösung lautet:
$$u_{\text{exakt}}(x, t) = \exp(-\alpha \pi^2 t) \sin(\pi x)$$

* **Raumdiskretisierung:** Finite-Volumen-Verfahren 2. Ordnung mit zentralen Differenzen auf äquidistantem Gitter. An den Rändern wird der Abstand $\Delta x / 2$ zwischen Zellmitte und Randfläche exakt berücksichtigt.
* **Zeitdiskretisierung:** Explizites Euler-Verfahren mit automatischer Schrittweitenberechnung unter Einhaltung des Stabilitätskriteriums:
  $$\frac{\alpha \Delta t}{\Delta x^2} \le 0{,}5$$

---

## Verifikation & Konvergenzanalyse

Für $\alpha = 0{,}1$ und $t_{\text{end}} = 0{,}5$ bei $\text{CFL} = 0{,}4$ wurden folgende $L_2$-Fehlernormen und experimentelle Konvergenzordnungen (EOC) ermittelt:

| Gitterzellen ($N$) | Zeitschritte | $L_2$-Fehler | Beobachtete Ordnung ($p$) |
|:------------------:|:------------:|:------------:|:-------------------------:|
| 20                 | 200          | $2{,}20 \times 10^{-4}$ | —                         |
| 40                 | 800          | $5{,}51 \times 10^{-5}$ | $\approx 2{,}00$          |
| 80                 | 3200         | $1{,}38 \times 10^{-5}$ | $\approx 2{,}00$          |
| 160                | 12800        | $3{,}44 \times 10^{-6}$ | $\approx 2{,}00$          |

Die theoretische räumliche Konvergenzordnung von $2{,}0$ wird exakt bestätigt.

---

## Bauen und Ausführen

Voraussetzungen: C++20-fähiger Compiler (z. B. GCC 11+, Clang 13+), CMake $\ge 3.16$, Git.

### 1. Konfigurieren und Kompilieren
```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build
```

### 2. Tests ausführen (Catch2)
```bash
ctest --test-dir build --output-on-failure
```

### 3. Solver ausführen (CSV-Export)
```bash
./build/heat1d 40 0.1 0.5 solution.csv
```

## Qualitätssicherung & CI-Pipeline
\begin{itemize}
\item Unit- & Konvergenztests: Implementiert mit Catch2 v3. Getestet werden Parametervalidierung, numerische Schranken (Maximumprinzip), absolute Fehlerschranken und die Konvergenzordnung.
\item GitHub Actions: Bei jedem Push und Pull Request wird das Projekt unter Linux (ubuntu-latest) automatisch konfiguriert, gebaut und getestet.
\item Mutationstests: Die Sensitivität der Tests wurde verifiziert, indem gezielt Fehler in die Randflussformulierung injiziert wurden. \item Fehlerhafte PRs werden von der CI zuverlässig abgewiesen.
\end{itemize}

## Werkzeuge & Transparenz
\begin{itemize}
\item C++20 / CMake: Entwicklung des Solvers und Build-Systems.
\item Catch2 / CTest: Testframework für Unit- und Konvergenztests.
\item GitHub Actions: CI-Automatisierung.
\item KI-Unterstützung: Claude und ChatGPT wurden als Sparringspartner für die Konzeption der CI-Pipeline-YAML und die Strukturierung der \item Catch2-Testfälle herangezogen. Alle numerischen Herleitungen, Code-Implementierungen und Testläufe wurden manuell verifiziert.
\end{itemize}

## Grenzen des Solvers
\begin{itemize}
\item Beschränkt auf 1D-Probleme und homogene Dirichlet-Randbedingungen.
\item Explizite Zeitintegration erfordert bei feinen Gittern kleine Zeitschritte
\end{itemize}