# Performance- und Skalierungsbericht

Dieser Bericht dokumentiert die Maßnahmen zur Laufzeit des Solvers, die OpenMP-Skalierungsmessung und einen Prüfplan für die noch offenen Ursachen.

## 1. Zusammenfassung

- Der Zeitschritt allokiert keinen Speicher mehr, und die OpenMP-Schleifen laufen nur ab $N \ge 1000$ parallel.
- Bis 2 Threads skaliert der Solver gut (Speedup 1,70, Effizienz 84,9 %).
- Mit 4 und 8 Threads wird er langsamer. Die Ursachen sind bisher Hypothesen und in Abschnitt 4 mit einem Prüfplan versehen.

## 2. Messaufbau

| Größe | Wert |
|---|---|
| Prozessor | Intel Core Ultra 7 258V: 4 P-Kerne und 4 LP-E-Kerne, 8 Threads, **kein Hyper-Threading** |
| Problemgröße | $N = 200\,000$ Zellen, 500 Zeitschritte |
| Programm | `build/benchmark`, gesteuert über `python/benchmark_scaling.py` (`OMP_NUM_THREADS` = 1, 2, 4, 8) |
| Kennzahlen | $S(p) = T(1)/T(p)$, $E(p) = S(p)/p$, MCUPS = $N \cdot \text{Schritte} / (T \cdot 10^6)$ mit $T$ in Sekunden |

<!-- TODO: Betriebssystem, Compiler und Version, Energieprofil (Netzbetrieb?), Anzahl der Wiederholungen und Median ergänzen. -->

## 3. Zero-Allocation im Zeitschritt

**Vorher:** `step()` legte in jedem Zeitschritt einen Vektor an:

```cpp
std::vector<double> fluxes(num_cells_ + 1, 0.0);
```

Bei 500 Schritten waren das 500 Heap-Allokationen und Freigaben.

**Jetzt:** Alle Arbeitsvektoren (`u_`, `u_new_`, `fluxes_`) sind Member der Klasse und werden einmal im Konstruktor angelegt. Der Zeitschritt tauscht nur noch Zeiger (`swap`) und allokiert nicht.

Ein separater Vorher-Nachher-Vergleich der Laufzeit ist nicht Teil dieses Berichts.

**Schwellwert für Parallelisierung:** Alle `#pragma omp parallel for`-Schleifen tragen `if(n >= 1000)`. Bei kleinen Gittern wäre der Aufwand für Thread-Start und Barrieren größer als der Gewinn.

## 4. Strong Scaling

| Threads | Rechenzeit (ms) | Speedup $S(p)$ | Effizienz $E(p)$ | Durchsatz (MCUPS) |
|:---:|:---:|:---:|:---:|:---:|
| 1 | 275,0 | 1,00 | 100,0 % | 363,6 |
| 2 | 162,0 | 1,70 | 84,9 % | 617,3 |
| 4 | 181,2 | 1,52 | 38,0 % | 552,0 |
| 8 | 716,6 | 0,38 | 4,8 % | 139,5 |

**Beobachtungen**

1. Von 1 auf 2 Threads sinkt die Rechenzeit deutlich (Speedup 1,70).
2. Mit 4 Threads (181 ms) ist der Lauf **langsamer** als mit 2 Threads (162 ms).
3. Mit 8 Threads (717 ms) ist der Lauf **langsamer** als mit 1 Thread (275 ms).

## 5. Mögliche Ursachen und Prüfplan

Die folgenden Punkte sind Hypothesen. Sie sind weder bestätigt noch ausgeschlossen.

| Hypothese | Begründung | Prüfung |
|---|---|---|
| **Ungleich schnelle Kerne** | Mit 8 Threads laufen auch die 4 LP-E-Kerne mit. Bei `schedule(static)` erhält jeder Thread gleich viele Zellen, und der langsamste Thread bestimmt an jeder Barriere die Zeit. | Threads an die P-Kerne binden (`OMP_PLACES=cores`, `OMP_PROC_BIND=close`) und 4 Threads messen. Zusätzlich `schedule(dynamic)` vergleichen. |
| **Cache- statt Hauptspeicherbandbreite** | Die Arbeitsmenge beträgt etwa $3 \times 200\,000 \times 8\,\text{B} \approx 4{,}8$ MB. Sie passt voraussichtlich in den gemeinsamen L3-Cache (12 MB), der Hauptspeicher wäre dann nicht der Engpass. | Gleiche Messung mit $N$ weit über der L3-Größe (z. B. $N = 5 \cdot 10^6$) und Vergleich der Skalierung. |
| **Synchronisation** | `step()` enthält zwei parallele Regionen, also 1000 implizite Barrieren in 500 Schritten. | Schleifen zu einer Region zusammenfassen oder Flussberechnung und Update fusionieren, dann neu messen. |
| **Leistungs- und Temperaturgrenzen** | Der Prozessor ist für Laptops mit niedriger Leistungsaufnahme ausgelegt. Takt und Leistung können mit der Last schwanken. | Mehrfach messen (Median), Netzbetrieb und Energieprofil dokumentieren, ggf. Wartezeit zwischen den Läufen. |

**Arithmetische Intensität (grobe Abschätzung):** Pro Zelle und Schritt fallen etwa 8 Gleitkommaoperationen an, bei etwa 40 bis 50 Byte Speichertraffic. Das ergibt etwa 0,15 bis 0,2 FLOP/Byte. Das Verfahren ist damit rechenarm und für Speicher- oder Cachezugriffe anfällig. Der Wert hängt von der konkreten Implementierung ab und ist nicht gemessen.

## 6. Offene Punkte

- Hardware- und Software-Details des Messaufbaus ergänzen (siehe Abschnitt 2).
- Mehrere Wiederholungen messen und den Median angeben.
- Prüfplan aus Abschnitt 5 abarbeiten und die Ergebnisse hier eintragen.
- Optional: Profiling mit `perf` und Vergleich der Laufzeit vor und nach dem Zero-Allocation-Umbau.
