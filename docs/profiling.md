# Performance- & Profiling-Bericht

Zur Identifikation von Flaschenhälsen und Analyse des Skalierungsverhaltens wurde der Solver auf Mehrkern-Hardware analysiert.

---

## 1. Ausgangszustand vs. Zero-Allocation Tuning

Vor der Optimierung allokierte die Zeitschleife in jedem Zeitschritt einen dynamischen Vektor:
```cpp
std::vector<double> fluxes(num_cells_ + 1, 0.0);
```

### Problem & Lösung:
- **Ursprünglicher Zustand:** Bei N = 200.000 und 1.000 Schritten wurden 1.000 dynamische Speicherallokationen (malloc/free) auf dem Heap durchgeführt. Dies führte zu unnötigem Cache-Thrashing und Speicherverwaltungs-Overhead.
- **Zero-Allocation-Tuning:** Sämtliche Arbeitsvektoren (fluxes_, u_new_) wurden als feste Member-Variablen in die Klasse verlagert und im Konstruktor einmalig alloziert. Die Zeitschleife führt nun **exakt 0 dynamische Allokationen** durch.

# 2. OpenMP-Skalierung & Hardwaregrenzen
Gemessen bei N = 200.000 Zellen über 500 Zeitsschritte.
**Beobachtung:**
- **1 $\rightarrow$ 2 Threads:** Klarer Speedup auf 1.70x (parallele Effizienz: 84,9%)
- **2 $\rightarrow$ 4 Threads:** Leichter Speedup auf 1,52% (38,0%)
- **8 Threads:** Starker Einbruch der Rechenzeit auf 0,38x (4,8% Effizienz)

## Ursachenanalyse:
1. **Memory-Bandwidth-Limit (Roofline-Modell):**
Ein 1D-Finite-Volumen-Stencil besitzt eine minimale Rechenintensität (wenige FLOPs pro geladenem Byte aus dem RAM). Ab 4 Threads sättigt der Datentransfer den Speicherbus der CPU; die Kerne warten auf Speicherzugriffe.
2. **Synchronisationsaufwand & Hyperthreading bei 8 Threads:**
Bei 500 Schritten fallen 1.000 OpenMP-Barrieren an. Wenn logische Hyperthreading-Kerne hinzugeschaltet werden, teilen sie sich dieselben physikalischen Caches und Bandbreiten, wodurch der Synchronisations-Overhead den Rechenzeitgewinn übersteigt.
3. **Schwellwert für Parallelisierung:**
Um Overhead bei kleinen Gittern zu vermeiden, wurde für die Schleifen eine Bedingung if (num_cells >= 1000) implementiert.