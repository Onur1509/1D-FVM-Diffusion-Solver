# Copilot Agent Instructions

- Halte dich strikt an die Regeln in `CLAUDE.md`.
- Schreibe modernen C++20-Code ohne dynamische Speicherallokationen in numerischen Zeitschleifen.
- Prüfe nach Codeänderungen immer sowohl CTest (`ctest --test-dir build`) als auch Pytest (`pytest python/tests`).
- Beachte das Stabilitätskriterium `alpha * dt / dx^2 <= 0.5`.