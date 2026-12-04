# KI-Coding-Agenten & Orchestrierungs-Workflow

In diesem Projekt werden KI-Coding-Agenten (wie Claude Code, GitHub Copilot im Agent Mode) nicht als reine Autovervollständigung genutzt, sondern systematisch im Software-Lifecycle orchestriert.

---

## 1. Kontextsteuerung über `CLAUDE.md`

Damit autonome Agenten in einer wissenschaftlichen Codebasis zielgerichtet arbeiten können, müssen sie die Systemgrenzen kennen. Die `CLAUDE.md` definiert:
* Verbindliche Build- und Testkommandos für C++ (CMake, CTest) und Python (Ruff, Pytest).
* Numerische Invarianten (z. B. Zero-Allocation in Zeitschleifen, Randabstand $\Delta x / 2$, CFL-Stabilitätsgrenze).
* Qualitätsstandards und Compiler-Flags (`-Wall -Wextra -Wpedantic`).

---

## 2. Multi-Rollen-Orchestrierung

Um Halluzinationen und Qualitätsverluste zu minimieren, wird der Entwicklungsprozess in drei getrennte Agenten-Persönlichkeiten aufgeteilt:

```text
+-----------------------+     Code     +-----------------------+
|  Numerical Developer  | ------------> |    QA Test Engineer   |
| (C++ Solver, OpenMP)  |               | (Catch2, Pytest, EOC) |
+-----------------------+               +-----------------------+
            ^                                       |
            |              Fix Prompt               v
            +------------------------------ +-----------------------+
                                            | CI & Code Reviewer    |
                                            | (Diagnose, Linter)    |
                                            +-----------------------+
```
1. Numerical Developer: Fokussiert auf Algorithmen, Speichereffizienz und Thread-Sicherheit.
2. QA Test Engineer: Entwickelt gezielt Schranken- und Mutationstests, um Grenzfälle und numerische Instabilitäten aufzudecken.
3. CI Reviewer: Überwacht Compiler-Warnungen, Ruff-Linting und analysiert im Fehlerfall Protokolle über scripts/ci_agent_diagnose.py
## 3. Automatisierte CI-Fehlerbehebung
Wenn CI-Pipelines rot schlagen (wie im nachgewiesenen Mutationstest bei verfälschtem Randabstand):
1. Fängt das Skript scripts/ci_agent_diagnose.py die CTest- und Pytest-Logs ab.
2. Der Fehler wird gegen die mathematische Formulierung in docs/herleitung.md und die Invarianten in CLAUDE.md gemappt.
3. Ein strukturierter Reparatur-Auftrag wird an den Agenten übergeben, der den Code repariert und die CI verifiziert.
