# Anweisungen für den Copilot Agent

- Halte dich an die Regeln in `CLAUDE.md`, insbesondere an die numerischen Invarianten (Randabstand `dx/2`, Stabilität `alpha * dt / dx^2 <= 0.5`).
- Schreibe modernen C++20-Code ohne dynamische Allokationen in der Zeitschleife.
- Führe nach Änderungen `ctest --test-dir build --output-on-failure` und `pytest python/tests` aus.
- Schwäche keine Tests ab, um sie grün zu machen.
- Erfinde keine Messwerte.
